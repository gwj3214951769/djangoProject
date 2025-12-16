from django.db import models


class Book(models.Model):
    id = models.BigAutoField(primary_key=True)
    channel = models.CharField(verbose_name="频道分类", max_length=32)
    category = models.CharField(verbose_name="类别", max_length=32)
    book_name = models.CharField(verbose_name="书名", max_length=255)
    author = models.CharField(verbose_name="作者", max_length=255)
    word_count = models.FloatField(verbose_name="字数(万字)")
    state = models.CharField(verbose_name="状态", max_length=16)
    last_update = models.DateField(verbose_name="最新更新时间")
    rating = models.FloatField(verbose_name="评分(分)")
    reading_count = models.FloatField(verbose_name="阅读量(万次)")
    popularity_value = models.FloatField(verbose_name="累计人气值(万)")
    img_src = models.FileField(verbose_name="图片", max_length=255, upload_to="book/")
    introduction = models.TextField(verbose_name="简介")

    class Meta:
        managed = True
        db_table = 'book'
        verbose_name = '小说数据'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.book_name


class User(models.Model):
    username = models.CharField(verbose_name="用户名", max_length=16)
    password = models.CharField(verbose_name="密码", max_length=64)
    email = models.EmailField(verbose_name="邮箱", max_length=64)
    mobile = models.CharField(verbose_name="手机号", max_length=11)
    image = models.FileField(verbose_name="头像", max_length=128, null=True, blank=True, upload_to="avatar/")

    class Meta:
        db_table = 'user'
        verbose_name = '普通用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username
