from django.shortcuts import render
from django.db.models import Count, Sum
from demo import models


def wordcloud_charts(request):
    """ echarts词云图"""

    # 各类型数量
    category_queryset = models.Book.objects.values("category").annotate(count=Count("category"))
    switch = request.GET.get('switch', "")
    if not switch:
        # 各作者作品总字数
        author_word_queryset = models.Book.objects.values("author").annotate(
            total_word_count=Sum("word_count"))
        # 作者作品总字数排行前200名
        top200_author_word_queryset = author_word_queryset.order_by("-total_word_count")[:200]
        title = "全频道"
    else:
        # 各作者作品总字数
        author_word_queryset = models.Book.objects.filter(channel=switch).values("author").annotate(
            total_word_count=Sum("word_count"))
        # 作者作品总字数排行前200名
        top200_author_word_queryset = author_word_queryset.order_by("-total_word_count")[:200]
        title = switch

    context = {
        'category_queryset': category_queryset,  # 各类型数量
        'top200_author_word_queryset': top200_author_word_queryset, # 作者作品总字数排行前200名
        'title': title,
    }

    return render(request, 'wordcloud_charts.html', context=context)
