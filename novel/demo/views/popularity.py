from django.shortcuts import render
from django.db.models import Avg, Count, Func, FloatField

from demo import models


class Round(Func):
    function = 'ROUND'  # 对应的SQL函数名
    arity = 2  # 接受两个参数 字段和保留小数位数
    output_field = FloatField()  # 指定输出为浮点类型


def popularity_analysis(request):
    """ 累计人气值分析 """

    # 状态平均累计人气值
    state_avg_popularity = models.Book.objects.values("state").annotate(avg=Round(Avg("popularity_value"), 2))

    word_count_popularity_dict = {}

    # 字数<=30 总累计人气值
    qs1 = models.Book.objects.filter(word_count__lte=30).aggregate(count1=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs1)

    # 30<字数<=50 总累计人气值
    qs2 = models.Book.objects.filter(word_count__gt=30, word_count__lt=50).aggregate(
        count2=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs2)

    # 50<字数<=100 总累计人气值
    qs3 = models.Book.objects.filter(word_count__gt=50, word_count__lt=100).aggregate(
        count3=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs3)

    # 100<字数<=200 总累计人气值
    qs4 = models.Book.objects.filter(word_count__gt=100, word_count__lt=200).aggregate(
        count4=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs4)

    # 200<字数<=300 总累计人气值
    qs5 = models.Book.objects.filter(word_count__gt=200, word_count__lt=300).aggregate(
        count5=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs5)

    # 300<字数<=500 总累计人气值
    qs6 = models.Book.objects.filter(word_count__gt=300, word_count__lt=500).aggregate(
        count6=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs6)

    # 字数>500 总累计人气值
    qs7 = models.Book.objects.filter(word_count__gte=500).aggregate(
        count7=Round(Count("popularity_value"), 2))
    word_count_popularity_dict.update(qs7)

    # 类别平均累计人气值前20
    category_avg_popularity = models.Book.objects.values("category").annotate(
        avg=Round(Avg("popularity_value"), 2)).order_by("-avg")[:20]

    # 各频道平均累计人气值
    channel_avg_popularity = models.Book.objects.values("channel").annotate(
        avg=Round(Avg("popularity_value"), 2))

    # 小说累计人气值前20
    book_queryset = models.Book.objects.values("book_name", "popularity_value").order_by("-popularity_value")[:20]
    # for book in book_queryset:
    #     print(book.book_name, book.popularity_value)

    # 散点图数据
    queryset = models.Book.objects.values("reading_count", "popularity_value")

    context = {
        'state_avg_popularity': state_avg_popularity,  # 状态平均累计人气值
        'word_count_popularity_dict': word_count_popularity_dict,  # 字数累计人气值
        'category_avg_popularity': category_avg_popularity,  # 类别平均累计人气值前20
        'channel_avg_popularity': channel_avg_popularity,  # 各频道平均累计人气值
        'book_queryset': book_queryset,  # 小说累计人气值前20
        'queryset': queryset   # 散点图数据
    }
    return render(request, 'popularity_analysis.html', context=context)
