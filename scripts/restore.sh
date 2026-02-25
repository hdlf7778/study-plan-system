#!/bin/bash
# 学习计划生成系统 - 数据库恢复脚本

BACKUP_FILE="$1"
DB_CONTAINER="studyplan_postgres_prod"
DB_NAME="study_plan_prod"

echo "=========================================="
echo "  学习计划生成系统 - 数据库恢复"
echo "=========================================="
echo ""

if [ -z "$BACKUP_FILE" ]; then
    echo "用法: $0 <backup_file>"
    echo ""
    echo "示例:"
    echo "  $0 /backups/studyplan/studyplan_20260225_140000.sql.gz"
    echo ""
    exit 1
fi

if [ ! -f "$BACKUP_FILE" ]; then
    echo "错误: 备份文件不存在: $BACKUP_FILE"
    echo ""
    exit 1
fi

echo "备份文件: $BACKUP_FILE"
echo ""

# 显示数据库警告
echo "警告: 此操作将覆盖当前数据库中的所有数据！"
echo "数据库: $DB_NAME"
echo ""
read -p "确定要继续吗？(输入 y 继续，其他键取消): "

if [ "$REPLY" != "y" ] && [ "$REPLY" != "Y" ]; then
    echo ""
    echo "操作已取消"
    echo ""
    exit 0
fi

echo ""
echo "开始恢复数据库..."
echo ""

# 解压并恢复数据库
if echo "$BACKUP_FILE" | grep -q ".gz$"; then
    gunzip -c "$BACKUP_FILE" | docker exec -i "$DB_CONTAINER" psql -U studyplan_prod -d "$DB_NAME"
else
    docker exec -i "$DB_CONTAINER" psql -U studyplan_prod -d "$DB_NAME" < "$BACKUP_FILE"
fi

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "  恢复成功！"
    echo "=========================================="
    echo ""
    exit 0
else
    echo ""
    echo "=========================================="
    echo "  恢复失败！"
    echo "=========================================="
    echo ""
    exit 1
fi
