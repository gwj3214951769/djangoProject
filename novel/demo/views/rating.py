from django.shortcuts import render
from django.db.models import Avg, Count, Func, FloatField

from demo import models


class Round(Func):
    function = 'ROUND'  # 对应的SQL函数名
    arity = 2  # 接受两个参数 字段和保留小数位数
    output_field = FloatField()  # 指定输出为浮点类型


def rating_analysis(request):
    """ 评分分析 """

    # 状态平均评分
    state_avg_rating = models.Book.objects.values("state").annotate(avg=Round(Avg("rating"), 2))

    # 各频道平均评分
    channel_avg_rating = models.Book.objects.values("channel").annotate(
        avg=Round(Avg("rating"), 2))

    # 评分对应数量
    rating_count = models.Book.objects.values("rating").annotate(rating_count=Count("rating")).order_by("rating")
    # for r in rating_count:
    #     print(r)

    # 类别平均评分前20
    category_avg_rating = models.Book.objects.values("category").annotate(
        avg=Round(Avg("rating"), 2)).order_by("-avg")[:20]

    # 小说评分前20
    book_queryset = models.Book.objects.all().order_by("-rating")[:20]


    context = {
        'state_avg_rating': state_avg_rating,  # 状态平均评分
        'channel_avg_rating': channel_avg_rating,  # 各频道平均评分
        'rating_count': rating_count,  # 评分对应数量
        'category_avg_rating': category_avg_rating,  # 类别平均评分前20
        'book_queryset': book_queryset  # 小说评分前20
    }

    return render(request, 'rating_analysis.html', context=context)
