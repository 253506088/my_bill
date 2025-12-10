"""
测试新增的时间对比功能API
运行前确保Flask应用正在运行
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_category_comparison():
    """测试类别对比API"""
    print("测试类别对比API...")
    
    url = f"{BASE_URL}/api/compare/categories"
    data = {
        "period1": "2024-01",
        "period2": "2024-02"
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✓ 类别对比API测试成功")
            print(f"  第一期大类数量: {len(result.get('period1', {}))}")
            print(f"  第二期大类数量: {len(result.get('period2', {}))}")
            
            # 显示第一个大类的详细信息
            if result.get('period1'):
                first_major = list(result['period1'].keys())[0]
                print(f"  示例大类: {first_major}")
                print(f"    总金额: {result['period1'][first_major]['total']}")
                print(f"    小类数量: {len(result['period1'][first_major]['items'])}")
        else:
            print(f"✗ 类别对比API测试失败: {response.status_code}")
            print(f"  响应: {response.text}")
    except Exception as e:
        print(f"✗ 类别对比API测试出错: {str(e)}")

def test_daily_trend_comparison():
    """测试日趋势对比API"""
    print("\n测试日趋势对比API...")
    
    url = f"{BASE_URL}/api/compare/daily-trend"
    data = {
        "period1": "2024-01",
        "period2": "2024-02"
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✓ 日趋势对比API测试成功")
            print(f"  第一期数据点数量: {len(result.get('period1', []))}")
            print(f"  第二期数据点数量: {len(result.get('period2', []))}")
            
            # 显示第一个数据点
            if result.get('period1') and len(result['period1']) > 0:
                first_point = result['period1'][0]
                print(f"  示例数据点: 第{first_point['day']}日, 金额: {first_point['amount']}")
        else:
            print(f"✗ 日趋势对比API测试失败: {response.status_code}")
            print(f"  响应: {response.text}")
    except Exception as e:
        print(f"✗ 日趋势对比API测试出错: {str(e)}")

def test_year_comparison():
    """测试年度对比"""
    print("\n测试年度对比...")
    
    # 测试类别对比（年度）
    url = f"{BASE_URL}/api/compare/categories"
    data = {
        "period1": "2023",
        "period2": "2024"
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            print("✓ 年度类别对比测试成功")
        else:
            print(f"✗ 年度类别对比测试失败: {response.status_code}")
    except Exception as e:
        print(f"✗ 年度类别对比测试出错: {str(e)}")
    
    # 测试日趋势对比（年度）
    url = f"{BASE_URL}/api/compare/daily-trend"
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✓ 年度趋势对比测试成功")
            print(f"  注意: 年度对比时，'day'字段代表月份(1-12)")
        else:
            print(f"✗ 年度趋势对比测试失败: {response.status_code}")
    except Exception as e:
        print(f"✗ 年度趋势对比测试出错: {str(e)}")

if __name__ == "__main__":
    print("=" * 50)
    print("开始测试新增的时间对比功能")
    print("=" * 50)
    
    # 检查服务是否运行
    try:
        response = requests.get(BASE_URL)
        print("✓ Flask服务正在运行\n")
    except:
        print("✗ Flask服务未运行，请先启动应用: python app.py\n")
        exit(1)
    
    # 运行测试
    test_category_comparison()
    test_daily_trend_comparison()
    test_year_comparison()
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)
