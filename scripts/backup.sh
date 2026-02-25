#!/bin/bash
# 学习计划生成系统 - 数据库备份脚本

BACKUP_DIR="/backups/studyplan"
TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
DB_CONTAINER="studyplan_postgres_prod"
DB_NAME="study_plan_prod"

# 创建备份目录
mkdir -p "$BACKUP_DIR"

echo "=========================================="
echo "  学习计划生成系统 - 数据库备份"
echo "  开始时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="
echo ""

# 备份数据库
echo "备份数据库..."
docker exec "$DB_CONTAINER" pg_dump -U studyplan_prod -d "$DB_NAME" 2>/dev/null | gzip > "$BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz"

# 验证备份
if [ -f "$BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz" ]; then
    SIZE=$(du -h "$BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz" | cut -f1)
    echo "备份成功！"
    echo "备份文件: $BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz"
    echo "文件大小: $SIZE"
    echo ""

    # 删除 7 天前的备份（保留 7 个备份）
    echo "清理旧备份..."
    find "$BACKUP_DIR" -name "studyplan_*.sql.gz" -mtime +7 -type f -print -delete
    DELETED=$(find "$BACKUP_DIR" -name "studyplan_*.sql.gz" -mtime +7 -type f | wc -l)
    if [ "$DELETED" -gt 0 ]; then
        echo "已删除 $DELETED 个旧备份"
    fi

    # 列出所有备份
    echo ""
    echo "=========================================="
    echo "  当前备份列表:"
    echo "=========================================="
    ls -lh "$BACKUP_DIR"
    echo ""
    echo "=========================================="
    echo "  备份完成！"
    echo "=========================================="

    exit 0
else
    echo ""
    echo "=========================================="
    echo "  备份失败！"
    echo "=========================================="
    echo ""
    exit 1
fi
