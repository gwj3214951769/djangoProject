from django.shortcuts import render
from django.db.models import Avg, Func, FloatField

from demo import models


class Round(Func):
    function = 'ROUND'  # 对应的SQL函数名
    arity = 2  # 接受两个参数 字段和保留小数位数
    output_field = FloatField()  # 指定输出为浮点类型


def reading_analysis(request):
    """ 阅读量分析 """

    # 状态平均阅读量
    state_avg_reading = models.Book.objects.values("state").annotate(avg=Round(Avg("reading_count"), 2))

    word_count_avg_reading_dict = {}

    # 字数<=30 平均阅读量
    qs1 = models.Book.objects.filter(word_count__lte=30).aggregate(avg1=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs1)

    # 30<字数<=50 平均阅读量
    qs2 = models.Book.objects.filter(word_count__gt=30, word_count__lt=50).aggregate(
        avg2=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs2)

    # 50<字数<=100 平均阅读量
    qs3 = models.Book.objects.filter(word_count__gt=50, word_count__lt=100).aggregate(
        avg3=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs3)

    # 100<字数<=200 平均阅读量
    qs4 = models.Book.objects.filter(word_count__gt=100, word_count__lt=200).aggregate(
        avg4=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs4)

    # 200<字数<=300 平均阅读量
    qs5 = models.Book.objects.filter(word_count__gt=200, word_count__lt=300).aggregate(
        avg5=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs5)

    # 300<字数<=500 平均阅读量
    qs6 = models.Book.objects.filter(word_count__gt=300, word_count__lt=500).aggregate(
        avg6=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs6)

    # 字数>500 平均阅读量
    qs7 = models.Book.objects.filter(word_count__gte=500).aggregate(
        avg7=Round(Avg("reading_count"), 2))
    word_count_avg_reading_dict.update(qs7)

    # 类别平均阅读量前20
    category_avg_reading = models.Book.objects.values("category").annotate(
        avg=Round(Avg("reading_count"), 2)).order_by("-avg")[:20]

    # 各频道平均阅读量
    channel_avg_reading = models.Book.objects.values("channel").annotate(
        avg=Round(Avg("reading_count"), 2))

    # 小说阅读量前20
    book_queryset = models.Book.objects.values("book_name", "reading_count").order_by("-reading_count")[:20]

    context = {
        'state_avg_reading': state_avg_reading,  # 状态平均阅读量
        'word_count_avg_reading_dict': word_count_avg_reading_dict,  # 字数平均阅读量
        'category_avg_reading': category_avg_reading,  # 类别平均阅读量前20
        'channel_avg_reading': channel_avg_reading,  # 各频道平均阅读量
        'book_queryset': book_queryset,  # 小说阅读量前20
    }

    return render(request, 'reading_analysis.html', context=context)
