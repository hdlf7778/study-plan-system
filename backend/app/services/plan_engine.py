from datetime import datetime, timedelta, date
from typing import List, Dict, Optional, Union
from sqlalchemy.orm import Session
from ..models import Student, Course, StudyPlan, PlanItem, StudentTimeSlot, CourseType


class PlanEngine:
    def __init__(self, db: Session):
        self.db = db

    def generate_plan(self, student_id: int, week_start: Union[datetime, date], auto_fill: bool = True) -> StudyPlan:
        student = self.db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError("Student not found")

        # Convert date to datetime if needed
        if isinstance(week_start, date) and not isinstance(week_start, datetime):
            week_start = datetime.combine(week_start, datetime.min.time())

        week_end = week_start + timedelta(days=6)

        # Create plan
        plan = StudyPlan(
            student_id=student_id,
            week_start=week_start,
            week_end=week_end,
            status="draft"
        )
        self.db.add(plan)
        self.db.flush()

        # Get student's time slots
        student_slots = self._get_student_time_grid(student)

        # Get available courses
        courses = self._get_student_courses(student)

        # Generate plan items
        plan_items = self._generate_plan_items(
            plan_id=plan.id,
            student_slots=student_slots,
            courses=courses,
            week_start=week_start
        )

        # Add items to database
        for item in plan_items:
            db_item = PlanItem(**item)
            self.db.add(db_item)

        self.db.commit()
        self.db.refresh(plan)
        return plan

    def _get_student_time_grid(self, student: Student) -> Dict[int, List[Dict]]:
        """Build a time grid from student's time slots"""
        grid = {i: [] for i in range(7)}  # 0-6 (Mon-Sun)

        for slot in student.time_slots:
            grid[slot.day_of_week].append({
                "start": slot.start_time,
                "end": slot.end_time,
                "available": True
            })

        # Sort each day's slots by start time
        for day in grid:
            grid[day].sort(key=lambda x: x["start"])

        return grid

    def _get_student_courses(self, student: Student) -> List[Course]:
        """Get courses matching student's directions"""
        direction_ids = [d.id for d in student.directions]
        if not direction_ids:
            return []

        courses = self.db.query(Course).filter(
            Course.direction_id.in_(direction_ids)
        ).order_by(Course.is_required.desc(), Course.created_at).all()

        return courses

    def _generate_plan_items(
        self,
        plan_id: int,
        student_slots: Dict[int, List[Dict]],
        courses: List[Course],
        week_start: datetime
    ) -> List[Dict]:
        """Generate plan items using the scheduling algorithm"""
        items = []

        # Separate live courses and other courses
        live_courses = [c for c in courses if c.type == CourseType.LIVE and c.live_time]
        other_courses = [c for c in courses if c.type != CourseType.LIVE or not c.live_time]

        # Step 1: Schedule live courses (fixed based on live_time)
        items.extend(self._schedule_live_courses(plan_id, live_courses, week_start))

        # Step 2: Mark time slots as used
        used_slots = self._get_used_slots(items, week_start)
        self._mark_slots_used(student_slots, used_slots)

        # Step 3: Schedule required courses (video, homework, other)
        items.extend(self._schedule_courses(plan_id, student_slots, other_courses, week_start, required_only=True))

        # Step 4: Fill remaining slots with optional courses
        remaining_courses = [c for c in other_courses if c not in items and not any(i.get('course_id') == c.id for i in items)]
        items.extend(self._schedule_courses(plan_id, student_slots, remaining_courses, week_start, required_only=False))

        # Sort items by day and time
        items.sort(key=lambda x: (x["day_of_week"], x["start_time"]))

        return items

    def _schedule_live_courses(
        self,
        plan_id: int,
        live_courses: List[Course],
        week_start: datetime
    ) -> List[Dict]:
        """Schedule live courses based on their live_time"""
        items = []
        week_end = week_start + timedelta(days=6)

        for course in live_courses:
            if course.live_time and week_start <= course.live_time <= week_end:
                day_of_week = course.live_time.weekday()
                start_time = course.live_time.strftime("%H:%M")
                end_minutes = course.live_time.hour * 60 + course.live_time.minute + course.duration
                end_hour = end_minutes // 60
                end_min = end_minutes % 60
                end_time = f"{end_hour:02d}:{end_min:02d}"

                items.append({
                    "plan_id": plan_id,
                    "course_id": course.id,
                    "day_of_week": day_of_week,
                    "start_time": start_time,
                    "end_time": end_time,
                    "title": course.title,
                    "description": course.description or "",
                    "is_fixed": 1,
                    "order_index": 0
                })

        return items

    def _get_used_slots(self, items: List[Dict], week_start: datetime) -> List[Dict]:
        """Get list of used time slots from existing items"""
        used = []
        for item in items:
            used.append({
                "day_of_week": item["day_of_week"],
                "start_time": item["start_time"],
                "end_time": item["end_time"]
            })
        return used

    def _mark_slots_used(self, student_slots: Dict[int, List[Dict]], used_slots: List[Dict]):
        """Mark time slots as used"""
        for day in student_slots:
            for slot in student_slots[day]:
                if slot["available"]:
                    for used in used_slots:
                        if used["day_of_week"] == day:
                            # Check for overlap
                            if self._time_overlaps(used["start_time"], used["end_time"], slot["start"], slot["end"]):
                                if slot["available"]:
                                    student_slots[day].remove(slot)
                                break

    def _time_overlaps(self, start1: str, end1: str, start2: str, end2: str) -> bool:
        """Check if two time ranges overlap"""
        s1 = self._time_to_minutes(start1)
        e1 = self._time_to_minutes(end1)
        s2 = self._time_to_minutes(start2)
        e2 = self._time_to_minutes(end2)

        return not (e1 <= s2 or e2 <= s1)

    def _time_to_minutes(self, time_str: str) -> int:
        """Convert HH:mm to minutes"""
        h, m = map(int, time_str.split(":"))
        return h * 60 + m

    def _minutes_to_time(self, minutes: int) -> str:
        """Convert minutes to HH:mm"""
        h = minutes // 60
        m = minutes % 60
        return f"{h:02d}:{m:02d}"

    def _schedule_courses(
        self,
        plan_id: int,
        student_slots: Dict[int, List[Dict]],
        courses: List[Course],
        week_start: datetime,
        required_only: bool = True
    ) -> List[Dict]:
        """Schedule non-live courses into available time slots"""
        items = []
        order_index = 0

        for course in courses:
            if required_only and not course.is_required:
                continue

            # Find a suitable slot
            for day in range(7):
                if day in student_slots and student_slots[day]:
                    # Try each slot
                    for slot in student_slots[day]:
                        if not slot["available"]:
                            continue

                        slot_duration = self._time_to_minutes(slot["end"]) - self._time_to_minutes(slot["start"])
                        if slot_duration >= course.duration:
                            start_time = slot["start"]
                            end_minutes = self._time_to_minutes(start_time) + course.duration
                            end_time = self._minutes_to_time(end_minutes)

                            items.append({
                                "plan_id": plan_id,
                                "course_id": course.id,
                                "day_of_week": day,
                                "start_time": start_time,
                                "end_time": end_time,
                                "title": course.title,
                                "description": course.description or "",
                                "is_fixed": 0,
                                "order_index": order_index
                            })

                            order_index += 1

                            # Update slot
                            remaining_time = slot_duration - course.duration
                            if remaining_time > 0:
                                slot["start"] = end_time
                            else:
                                slot["available"] = False
                                student_slots[day].remove(slot)

                            break
                    else:
                        continue
                    break

        return items
