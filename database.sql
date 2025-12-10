-- 创建数据库
CREATE DATABASE IF NOT EXISTS my_bill DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE my_bill;

-- 账单记录表
CREATE TABLE IF NOT EXISTS bill_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(10, 2) NOT NULL COMMENT '支出金额',
    time_range VARCHAR(100) COMMENT '时间范围',
    category_major VARCHAR(50) COMMENT '支出大类',
    category_minor VARCHAR(50) COMMENT '支出小类',
    account VARCHAR(50) COMMENT '账户',
    transaction_time DATETIME COMMENT '交易时间',
    member VARCHAR(50) COMMENT '成员',
    note TEXT COMMENT '备注',
    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
    INDEX idx_transaction_time (transaction_time),
    INDEX idx_category_major (category_major),
    INDEX idx_category_minor (category_minor)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='账单记录表';
