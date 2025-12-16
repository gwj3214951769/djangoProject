from django.shortcuts import render
from django.db.models import Count, Max, Avg, Func, FloatField

from demo import models


class Round(Func):
    function = 'ROUND'  # 对应的SQL函数名
    arity = 2  # 接受两个参数：字段和保留小数位数
    output_field = FloatField()  # 指定输出为浮点类型


def home_charts(request):
    """ 主页图表 """

    # 数据总数
    count = models.Book.objects.all().count()

    # 平均评分、平均阅读量（保留两位小数）、最高累计人气值
    res_dict = models.Book.objects.aggregate(avg_rating=Round(Avg('rating'), 2),
                                             avg_reading=Round(Avg('reading_count'), 2),
                                             max_popularity=Max('popularity_value'))

    # 各频道数量
    channel_queryset = models.Book.objects.values("channel").annotate(count=Count("channel"))

    # 接收频道切换数据
    switch1 = request.GET.get("switch1", "")
    # 切换频道
    if not switch1:
        # 状态数量
        state_queryset = models.Book.objects.values("state").annotate(count=Count("state"))
        title1 = "全频道"
    else:
        state_queryset = models.Book.objects.filter(channel=switch1).values("state").annotate(count=Count("state"))
        title1 = switch1

    # 接收频道切换数据
    switch2 = request.GET.get("switch2", "")
    # 切换频道
    if not switch2:
        # 全部频道各小说类型对应数量
        channel_category_queryset = models.Book.objects.values("category").annotate(count=Count("category"))
        title2 = "全频道"
    else:
        # 单个频道小说各类型对应数量
        channel_category_queryset = models.Book.objects.filter(channel=switch2).values("category").annotate(
            count=Count("category"))
        title2 = switch2

    context = {
        'count': count,  # 数据总数
        'channel_queryset': channel_queryset,  # 各频道对应数量
        'channel_category_queryset': channel_category_queryset,  # 单个频道小说各类型对应数量
        'title2': title2,  # 频道小说各类型环形图部分标题
        'state_queryset': state_queryset,  # 小说状态数量
        'title1': title1,  # 小说状态饼图部分标题
        'res_dict': res_dict  # 平均评分、平均阅读量、最高累计人气值

    }

    return render(request, 'home_charts.html', context=context)
