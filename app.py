import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from config import Config
from excel_parser import parse_excel
from db import insert_bill_records, get_all_records, get_db_connection
import traceback

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# 确保上传文件夹存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """首页 - 数据分析"""
    return render_template('dashboard.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传"""
    if 'files[]' not in request.files:
        flash('没有选择文件', 'error')
        return redirect(url_for('index'))
    
    files = request.files.getlist('files[]')
    success_count = 0
    error_messages = []
    
    for file in files:
        if file and file.filename and allowed_file(file.filename):
            try:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # 解析Excel
                records = parse_excel(filepath)
                
                # 插入数据库
                if records:
                    insert_bill_records(records)
                    success_count += 1
                
                # 删除临时文件
                os.remove(filepath)
            except Exception as e:
                error_messages.append(f"{file.filename}: {str(e)}")
    
    if success_count > 0:
        flash(f'成功上传并解析 {success_count} 个文件', 'success')
    if error_messages:
        for msg in error_messages:
            flash(msg, 'error')
    
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    """数据展示页面"""
    return render_template('dashboard.html')

@app.route('/upload-page')
def upload_page():
    """上传页面"""
    return render_template('upload.html')

@app.route('/api/statistics')
def get_statistics():
    """获取统计数据API"""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 按天统计
            sql = """
                SELECT 
                    DATE_FORMAT(transaction_time, '%Y-%m-%d') as day,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM bill_records
                WHERE transaction_time IS NOT NULL
                GROUP BY DATE_FORMAT(transaction_time, '%Y-%m-%d')
                ORDER BY day
            """
            logger.info(f"执行SQL: {sql}")
            cursor.execute(sql)
            daily_data = cursor.fetchall()
            
            # 按大类统计
            sql = """
                SELECT 
                    category_major,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM bill_records
                WHERE category_major IS NOT NULL AND category_major != ''
                GROUP BY category_major
                ORDER BY total_amount DESC
            """
            logger.info(f"执行SQL: {sql}")
            cursor.execute(sql)
            category_data = cursor.fetchall()
            
            # 按账户统计
            sql = """
                SELECT 
                    account,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM bill_records
                WHERE account IS NOT NULL AND account != ''
                GROUP BY account
                ORDER BY total_amount DESC
            """
            logger.info(f"执行SQL: {sql}")
            cursor.execute(sql)
            account_data = cursor.fetchall()
            
            # 获取筛选器选项
            sql = "SELECT DISTINCT time_range FROM bill_records WHERE time_range IS NOT NULL AND time_range != '' ORDER BY time_range"
            logger.info(f"执行SQL: {sql}")
            cursor.execute(sql)
            time_ranges = [row['time_range'] for row in cursor.fetchall()]
            
            sql = "SELECT DISTINCT category_major FROM bill_records WHERE category_major IS NOT NULL AND category_major != '' ORDER BY category_major"
            logger.info(f"执行SQL: {sql}")
            cursor.execute(sql)
            categories = [row['category_major'] for row in cursor.fetchall()]
            
        return jsonify({
            'daily': daily_data,
            'category': category_data,
            'account': account_data,
            'filters': {
                'time_ranges': time_ranges,
                'categories': categories
            }
        })
    finally:
        connection.close()

@app.route('/api/compare', methods=['POST'])
def compare_periods():
    """时间对比API"""
    data = request.get_json()
    compare_type = data.get('compare_type')
    period1 = data.get('period1')
    period2 = data.get('period2')
    time_range_filter = data.get('time_range', '')
    category_filter = data.get('category', '')
    
    logger.info(f"时间对比请求: type={compare_type}, period1={period1}, period2={period2}, time_range={time_range_filter}, category={category_filter}")
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 构建WHERE条件
            where_conditions = ["transaction_time IS NOT NULL"]
            if time_range_filter:
                where_conditions.append(f"time_range = '{time_range_filter}'")
            if category_filter:
                where_conditions.append(f"category_major = '{category_filter}'")
            where_clause = " AND ".join(where_conditions)
            
            # 根据输入格式判断是年份还是月份
            if '-' in period1:
                # 月份格式 YYYY-MM
                date_format = '%Y-%m'
                period1_condition = f"DATE_FORMAT(transaction_time, '%Y-%m') = '{period1}'"
                period2_condition = f"DATE_FORMAT(transaction_time, '%Y-%m') = '{period2}'"
            else:
                # 年份格式 YYYY
                date_format = '%Y'
                period1_condition = f"YEAR(transaction_time) = {period1}"
                period2_condition = f"YEAR(transaction_time) = {period2}"
            
            # 查询第一个时期
            sql1 = f"""
                SELECT SUM(amount) as total_amount, COUNT(*) as count
                FROM bill_records
                WHERE {where_clause} AND {period1_condition}
            """
            logger.info(f"执行SQL: {sql1}")
            cursor.execute(sql1)
            result1 = cursor.fetchone()
            
            # 查询第二个时期
            sql2 = f"""
                SELECT SUM(amount) as total_amount, COUNT(*) as count
                FROM bill_records
                WHERE {where_clause} AND {period2_condition}
            """
            logger.info(f"执行SQL: {sql2}")
            cursor.execute(sql2)
            result2 = cursor.fetchone()
            
        return jsonify({
            'period1_amount': float(result1['total_amount'] or 0),
            'period1_count': result1['count'] or 0,
            'period2_amount': float(result2['total_amount'] or 0),
            'period2_count': result2['count'] or 0
        })
    finally:
        connection.close()

@app.route('/api/kline')
def get_kline_data():
    """获取K线图数据API"""
    granularity = request.args.get('granularity', 'day')
    logger.info(f"K线图请求: granularity={granularity}")
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            if granularity == 'day':
                # 按天
                sql = """
                    SELECT 
                        DATE_FORMAT(transaction_time, '%Y-%m-%d') as date,
                        SUM(amount) as total_amount,
                        COUNT(*) as count
                    FROM bill_records
                    WHERE transaction_time IS NOT NULL
                    GROUP BY DATE_FORMAT(transaction_time, '%Y-%m-%d')
                    ORDER BY date
                """
            elif granularity == '5day':
                # 按5日（使用周数来近似）
                sql = """
                    SELECT 
                        DATE_FORMAT(MIN(transaction_time), '%Y-%m-%d') as date,
                        SUM(amount) as total_amount,
                        COUNT(*) as count
                    FROM bill_records
                    WHERE transaction_time IS NOT NULL
                    GROUP BY YEARWEEK(transaction_time, 1)
                    ORDER BY MIN(transaction_time)
                """
            else:  # month
                # 按月
                sql = """
                    SELECT 
                        DATE_FORMAT(transaction_time, '%Y-%m') as date,
                        SUM(amount) as total_amount,
                        COUNT(*) as count
                    FROM bill_records
                    WHERE transaction_time IS NOT NULL
                    GROUP BY DATE_FORMAT(transaction_time, '%Y-%m')
                    ORDER BY date
                """
            
            logger.info(f"执行SQL: {sql}")
            cursor.execute(sql)
            result = cursor.fetchall()
            
        return jsonify(result)
    finally:
        connection.close()

@app.route('/api/compare/categories', methods=['POST'])
def compare_categories():
    """时间对比 - 按大类和小类统计"""
    data = request.get_json()
    period1 = data.get('period1')
    period2 = data.get('period2')
    
    logger.info(f"类别对比请求: period1={period1}, period2={period2}")
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 判断是年份还是月份
            if '-' in period1:
                period1_condition = f"DATE_FORMAT(transaction_time, '%Y-%m') = '{period1}'"
                period2_condition = f"DATE_FORMAT(transaction_time, '%Y-%m') = '{period2}'"
            else:
                period1_condition = f"YEAR(transaction_time) = {period1}"
                period2_condition = f"YEAR(transaction_time) = {period2}"
            
            # 查询第一个时期的大类和小类
            sql1 = f"""
                SELECT 
                    category_major,
                    category_minor,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM bill_records
                WHERE transaction_time IS NOT NULL 
                    AND category_major IS NOT NULL 
                    AND category_major != ''
                    AND {period1_condition}
                GROUP BY category_major, category_minor
                ORDER BY category_major, total_amount DESC
            """
            cursor.execute(sql1)
            result1 = cursor.fetchall()
            
            # 查询第二个时期的大类和小类
            sql2 = f"""
                SELECT 
                    category_major,
                    category_minor,
                    SUM(amount) as total_amount,
                    COUNT(*) as count
                FROM bill_records
                WHERE transaction_time IS NOT NULL 
                    AND category_major IS NOT NULL 
                    AND category_major != ''
                    AND {period2_condition}
                GROUP BY category_major, category_minor
                ORDER BY category_major, total_amount DESC
            """
            cursor.execute(sql2)
            result2 = cursor.fetchall()
            
        # 组织数据结构
        def organize_data(results):
            data = {}
            for row in results:
                major = row['category_major']
                minor = row['category_minor'] or '未分类'
                amount = float(row['total_amount'])
                
                if major not in data:
                    data[major] = {'total': 0, 'items': []}
                data[major]['total'] += amount
                data[major]['items'].append({
                    'minor': minor,
                    'amount': amount,
                    'count': row['count']
                })
            return data
        
        return jsonify({
            'period1': organize_data(result1),
            'period2': organize_data(result2)
        })
    finally:
        connection.close()

@app.route('/api/compare/daily-trend', methods=['POST'])
def compare_daily_trend():
    """时间对比 - 日收支趋势"""
    data = request.get_json()
    period1 = data.get('period1')
    period2 = data.get('period2')
    
    logger.info(f"日趋势对比请求: period1={period1}, period2={period2}")
    
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 判断是年份还是月份
            if '-' in period1:
                # 月份格式，按日统计
                sql1 = f"""
                    SELECT 
                        DAY(transaction_time) as day,
                        SUM(amount) as total_amount
                    FROM bill_records
                    WHERE DATE_FORMAT(transaction_time, '%Y-%m') = '{period1}'
                    GROUP BY DAY(transaction_time)
                    ORDER BY day
                """
                sql2 = f"""
                    SELECT 
                        DAY(transaction_time) as day,
                        SUM(amount) as total_amount
                    FROM bill_records
                    WHERE DATE_FORMAT(transaction_time, '%Y-%m') = '{period2}'
                    GROUP BY DAY(transaction_time)
                    ORDER BY day
                """
            else:
                # 年份格式，按月统计
                sql1 = f"""
                    SELECT 
                        MONTH(transaction_time) as day,
                        SUM(amount) as total_amount
                    FROM bill_records
                    WHERE YEAR(transaction_time) = {period1}
                    GROUP BY MONTH(transaction_time)
                    ORDER BY day
                """
                sql2 = f"""
                    SELECT 
                        MONTH(transaction_time) as day,
                        SUM(amount) as total_amount
                    FROM bill_records
                    WHERE YEAR(transaction_time) = {period2}
                    GROUP BY MONTH(transaction_time)
                    ORDER BY day
                """
            
            cursor.execute(sql1)
            result1 = cursor.fetchall()
            
            cursor.execute(sql2)
            result2 = cursor.fetchall()
            
        return jsonify({
            'period1': [{'day': r['day'], 'amount': float(r['total_amount'])} for r in result1],
            'period2': [{'day': r['day'], 'amount': float(r['total_amount'])} for r in result2]
        })
    finally:
        connection.close()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
