import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 输出文件
output_file = open('analysis_report.txt', 'w', encoding='utf-8')

def print_both(message):
    print(message)
    output_file.write(message + '\n')

def generate_mock_data():
    """生成模拟的在线教育学习数据"""
    np.random.seed(42)
    
    # 生成日期范围（过去30天）
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # 学员ID和课程ID
    student_ids = [f'STU{i:03d}' for i in range(1, 51)]
    course_ids = [f'COURSE{i:02d}' for i in range(1, 11)]
    
    data = []
    for date in dates:
        # 每天随机生成50-150条学习记录
        daily_records = np.random.randint(50, 150)
        for _ in range(daily_records):
            student_id = np.random.choice(student_ids)
            course_id = np.random.choice(course_ids)
            
            # 学习时长：大部分在0.5-8小时之间，少量异常值
            if np.random.random() < 0.05:
                # 5%概率生成异常值（0或超过24小时）
                duration = np.random.choice([0, np.random.randint(25, 48)])
            else:
                duration = np.random.uniform(0.5, 8)
            
            # 完成状态
            completion_status = np.random.choice([0, 1], p=[0.3, 0.7])
            
            data.append({
                '学员ID': student_id,
                '课程ID': course_id,
                '学习时长': round(duration, 2),
                '完成状态': completion_status,
                '学习日期': date
            })
    
    df = pd.DataFrame(data)
    print_both(f"生成模拟数据：{len(df)}条记录")
    return df

def clean_data(df):
    """清洗异常数据：时长为0或超过24小时"""
    print_both("\n=== 数据清洗 ===")
    print_both(f"原始数据条数：{len(df)}")
    
    # 标记异常数据
    mask_abnormal = (df['学习时长'] <= 0) | (df['学习时长'] > 24)
    print_both(f"异常数据条数：{mask_abnormal.sum()}")
    print_both(f"异常数据占比：{mask_abnormal.mean():.2%}")
    
    # 清洗后的数据
    df_clean = df[~mask_abnormal].copy()
    print_both(f"清洗后数据条数：{len(df_clean)}")
    
    return df_clean

def weekly_average_duration(df):
    """按周统计每周平均学习时长"""
    print_both("\n=== 按周统计每周平均学习时长 ===")
    
    # 设置学习日期为索引并按周分组
    df['学习日期'] = pd.to_datetime(df['学习日期'])
    df_weekly = df.set_index('学习日期').resample('W')['学习时长'].agg(
        总学习时长='sum',
        学习人次='count',
        平均学习时长='mean'
    ).reset_index()
    
    # 格式化日期显示
    df_weekly['学习日期'] = df_weekly['学习日期'].dt.strftime('%Y年第%W周')
    df_weekly['平均学习时长'] = df_weekly['平均学习时长'].round(2)
    
    print_both(str(df_weekly[['学习日期', '总学习时长', '学习人次', '平均学习时长']]))
    return df_weekly

def plot_daily_trend(df):
    """用折线图展示每日学习时长趋势并说明分析意义"""
    print_both("\n=== 每日学习时长趋势分析 ===")
    
    # 按日统计
    df['学习日期'] = pd.to_datetime(df['学习日期'])
    df_daily = df.groupby('学习日期')['学习时长'].agg(
        总学习时长='sum',
        平均学习时长='mean'
    ).reset_index()
    
    # 创建图表
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # 图1：每日总学习时长趋势
    ax1.plot(df_daily['学习日期'], df_daily['总学习时长'], marker='o', color='#2196F3', linewidth=2)
    ax1.set_title('每日总学习时长趋势图', fontsize=14, pad=20)
    ax1.set_ylabel('总学习时长（小时）', fontsize=12)
    ax1.grid(True, alpha=0.3)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    
    # 图2：每日平均学习时长趋势
    ax2.plot(df_daily['学习日期'], df_daily['平均学习时长'], marker='s', color='#4CAF50', linewidth=2)
    ax2.set_title('每日平均学习时长趋势图', fontsize=14, pad=20)
    ax2.set_xlabel('日期', fontsize=12)
    ax2.set_ylabel('平均学习时长（小时）', fontsize=12)
    ax2.grid(True, alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('daily_learning_trend.png', dpi=300, bbox_inches='tight')
    print_both("趋势图已保存为：daily_learning_trend.png")
    
    # 分析意义说明
    analysis_mean = """
=== 折线图分析意义 ===
1. 总学习时长趋势：
   - 可以观察平台整体学习活跃度的变化规律
   - 识别学习高峰期（如周末、假期）和低谷期
   - 评估运营活动对学习行为的影响效果

2. 平均学习时长趋势：
   - 反映学员单次学习的专注度和学习深度
   - 稳定的平均时长表明学员学习习惯良好
   - 突然下降可能提示课程内容或体验存在问题

3. 业务应用：
   - 根据高峰时段合理安排服务器资源
   - 在学习低谷期推出激励活动提升活跃度
   - 结合平均时长优化课程章节设计
    """
    print_both(analysis_mean)

def analyze_course_completion(df):
    """分析课程完成率并说明饼图展示的优缺点"""
    print_both("\n=== 课程完成率分析 ===")
    
    # 按课程统计完成率
    course_completion = df.groupby('课程ID').agg(
        学习人次=('完成状态', 'count'),
        完成人次=('完成状态', 'sum'),
        完成率=('完成状态', 'mean')
    ).reset_index()
    
    course_completion['完成率'] = (course_completion['完成率'] * 100).round(2)
    print_both(str(course_completion))
    
    # 整体完成情况
    total_learn = len(df)
    total_complete = df['完成状态'].sum()
    complete_rate = (total_complete / total_learn * 100).round(2)
    
    print_both(f"\n整体学习人次：{total_learn}")
    print_both(f"完成人次：{total_complete}")
    print_both(f"整体完成率：{complete_rate}%")
    
    # 绘制饼图
    fig, ax = plt.subplots(figsize=(8, 8))
    labels = ['已完成', '未完成']
    sizes = [total_complete, total_learn - total_complete]
    colors = ['#4CAF50', '#FF9800']
    explode = (0.05, 0)
    
    ax.pie(sizes, explode=explode, labels=labels, colors=colors,
           autopct='%1.1f%%', shadow=True, startangle=90)
    ax.axis('equal')
    plt.title('课程完成状态分布', fontsize=14, pad=20)
    plt.savefig('completion_pie_chart.png', dpi=300, bbox_inches='tight')
    print_both("饼图已保存为：completion_pie_chart.png")
    
    # 饼图优缺点说明
    pie_chart_pros_cons = """
=== 饼图展示课程完成率的优缺点 ===
【优点】
1. 直观易懂：各部分占比一目了然，适合展示整体构成
2. 视觉冲击力强：色彩和面积对比能快速抓住注意力
3. 适用场景广：适合展示完成/未完成、各课程占比等分类数据

【缺点】
1. 类别过多时混乱：课程数量超过5-6个时，标签重叠难以辨认
2. 精确对比困难：人眼对面积的判断不够精准，难区分相近比例
3. 无法展示趋势：只能展示某一时刻的静态数据，无法反映变化
4. 负数和零值问题：无法有效展示零完成率或负增长的数据

【使用建议】
- 类别≤5个时使用饼图，超过则建议使用条形图
- 需精确比较时，配合具体数值表格展示
- 展示变化趋势时，改用折线图或柱状图
    """
    print_both(pie_chart_pros_cons)

def main():
    """主函数"""
    print_both("=" * 60)
    print_both("在线教育学习数据分析")
    print_both("=" * 60)
    
    # 1. 生成/加载数据
    df = generate_mock_data()
    
    # 2. 数据清洗
    df_clean = clean_data(df)
    
    # 3. 按周统计平均学习时长
    df_weekly = weekly_average_duration(df_clean)
    
    # 4. 每日学习时长趋势图
    plot_daily_trend(df_clean)
    
    # 5. 课程完成率分析及饼图优缺点
    analyze_course_completion(df_clean)
    
    print_both("=" * 60)
    print_both("数据分析完成！")
    print_both("=" * 60)
    
    # 关闭输出文件
    output_file.close()

if __name__ == "__main__":
    main()
