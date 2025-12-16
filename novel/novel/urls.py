"""novel URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.urls import path, re_path
from django.views.static import serve
from django.views.generic.base import RedirectView

from demo.views import books, home, wordcloud, user, popularity, reading, rating, predict

urlpatterns = [
    path('admin/', admin.site.urls),
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}, name='media'),

    # 小说管理
    path('book/list/', books.book_list, name='book_list'),
    path('book/add/', books.book_add, name='book_add'),
    path('book/<int:book_id>/edit/', books.book_edit, name='book_edit'),
    path('book/<int:book_id>/delete/', books.book_delete, name='book_delete'),

    # 根路径跳转到主页
    path('', RedirectView.as_view(url='/home/')),

    # 主页
    path('home/', home.home_charts, name='home_charts'),

    # 词云图
    path('wordcloud/charts/', wordcloud.wordcloud_charts, name='wordcloud_charts'),

    # 用户登录
    path('login/', user.login, name='login'),

    # 图片验证码
    path('image/captcha/', user.image_captcha, name='image_captcha'),

    # 注销
    path('logout/', user.logout, name='logout'),

    # 用户注册
    path('register/', user.register, name='register'),

    # 用户信息修改
    path('user/edit/', user.user_edit, name='user_edit'),

    # 累计人气值分析
    path('popularity/analysis/', popularity.popularity_analysis, name='popularity_analysis'),

    # 阅读量分析
    path('reading/analysis/', reading.reading_analysis, name='reading_analysis'),

    # 评分分析
    path('rating/analysis/', rating.rating_analysis, name='rating_analysis'),

    # 评分预测
    path('predict/', predict.predict, name='predict'),

]
