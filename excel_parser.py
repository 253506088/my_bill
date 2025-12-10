import pandas as pd
from datetime import datetime
import os

def parse_excel(file_path):
    """解析Excel文件"""
    try:
        # 根据文件扩展名选择合适的引擎
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext == '.xls':
            # 老版本Excel使用xlrd引擎
            df = pd.read_excel(file_path, engine='xlrd', header=None)
        else:
            # 新版本Excel使用openpyxl引擎
            df = pd.read_excel(file_path, engine='openpyxl', header=None)
        
        # 打印调试信息
        print(f"Excel文件列数: {len(df.columns)}")
        print(f"Excel文件行数: {len(df)}")
        print(f"前几行数据:\n{df.head(10)}")
        
        # Excel的列结构（从第4行开始）：
        # A列(0): 金额
        # B列(1): 支出大类
        # C列(2): 支出小类
        # D列(3): 账户
        # E列(4): 时间（交易时间）
        # F列(5): 成员
        # G列(6): 备注
        
        records = []
        for index, row in df.iterrows():
            # 跳过前3行（总计信息和表头）
            if index < 3:
                continue
            
            # 检查第一列是否为空，如果为空则跳过
            if pd.isna(row.iloc[0]) or str(row.iloc[0]).strip() == '':
                continue
            
            try:
                # 解析金额
                amount_str = str(row.iloc[0]).strip()
                # 移除可能的逗号分隔符
                amount_str = amount_str.replace(',', '')
                amount = float(amount_str)
            except:
                print(f"警告: 第{index+1}行金额解析失败，跳过该行")
                continue
            
            # 安全获取各列数据
            def safe_get(row, col_index, default=''):
                try:
                    if col_index < len(row):
                        val = row.iloc[col_index]
                        return str(val).strip() if not pd.isna(val) else default
                    return default
                except:
                    return default
            
            # 根据新的列结构读取数据
            category_major = safe_get(row, 1)  # B列: 支出大类
            category_minor = safe_get(row, 2)  # C列: 支出小类
            account = safe_get(row, 3)         # D列: 账户
            member = safe_get(row, 5)          # F列: 成员
            note = safe_get(row, 6)            # G列: 备注
            
            # time_range 字段设为空，因为新格式没有这个字段
            time_range = ''
            
            # 打印前几行的详细信息用于调试
            if index <= 5:
                print(f"\n第{index+1}行详细数据:")
                for i in range(min(7, len(row))):
                    print(f"  列{i}: {row.iloc[i]} (类型: {type(row.iloc[i]).__name__})")
            
            # 处理交易时间（E列，索引4）
            transaction_time = None
            if len(row) > 4 and not pd.isna(row.iloc[4]):
                try:
                    time_val = row.iloc[4]
                    if index <= 5:
                        print(f"第{index+1}行时间值: {time_val}, 类型: {type(time_val)}")
                    
                    if isinstance(time_val, datetime):
                        transaction_time = time_val
                    elif isinstance(time_val, str):
                        # 尝试多种日期格式
                        for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d', '%Y/%m/%d %H:%M:%S', '%Y/%m/%d']:
                            try:
                                transaction_time = datetime.strptime(time_val.strip(), fmt)
                                if index <= 5:
                                    print(f"第{index+1}行时间解析成功: {transaction_time}")
                                break
                            except:
                                continue
                        if transaction_time is None:
                            transaction_time = pd.to_datetime(time_val)
                            if index <= 5:
                                print(f"第{index+1}行时间通过pd.to_datetime解析: {transaction_time}")
                    else:
                        transaction_time = pd.to_datetime(time_val)
                        if index <= 5:
                            print(f"第{index+1}行时间通过pd.to_datetime解析: {transaction_time}")
                except Exception as e:
                    print(f"警告: 第{index+1}行时间解析失败: {e}, 原始值: {row.iloc[4] if len(row) > 4 else 'N/A'}")
                    transaction_time = None
            else:
                if index <= 5:
                    print(f"第{index+1}行: E列（时间）为空或不存在")
            
            records.append((
                amount,
                time_range,
                category_major,
                category_minor,
                account,
                transaction_time,
                member,
                note
            ))
        
        print(f"成功解析 {len(records)} 条记录")
        return records
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise Exception(f"解析Excel文件失败: {str(e)}")
