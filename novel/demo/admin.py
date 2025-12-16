from django.contrib import admin
from .models import User, Book


admin.site.site_header = '小说数据分析系统'  # 登录页和顶部标题
admin.site.site_title = 'Admin'     # 浏览器标签页标题
admin.site.index_title = '后台管理'   # 首页副标题


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'book_name', 'introduction', 'author', 'state', 'last_update', 'channel', 'category')
    list_display_links = ('id', 'book_name', 'author')  # 设置字段链接
    search_fields = ('id', 'book_name', 'author', 'channel', 'category')  # 设置搜索字段
    list_filter = ('channel', 'state', 'last_update')  # 过滤器
    list_per_page = 20   # 每页显示数据量


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'password', 'email', 'mobile', 'image') # 显示字段
    list_display_links = ('id', 'username')
    search_fields = ('id', 'username', 'email', 'mobile')
    list_editable = ('email', 'mobile')  # 页面上可直接编辑字段
    list_per_page = 20


# admin.site.register(User, UserAdmin)
# admin.site.register(Book, BookAdmin)
