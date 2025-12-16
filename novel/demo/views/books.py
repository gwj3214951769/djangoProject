import os

from django import forms
from django.db.models import Q
from django.shortcuts import render, redirect

from demo import models
from demo.utils.pagination import Pagination


# 书籍添加修改ModelForm
class BookModelForm(forms.ModelForm):
    class Meta:
        model = models.Book
        fields = "__all__"
        # 设置channel和state字段的插件为下拉列表
        widgets = {
            "channel": forms.Select(
                choices=[("男生原创", "男生原创"), ("女生原创", "女生原创"), ("出版图书", "出版图书")]),
            "state": forms.Select(choices=[("连载中", "连载中"), ("完结", "完结")])
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 循环ModelForm中的所有字段，给每个字段的插件设置CSS样式
        for name, field in self.fields.items():
            # 排除 img_src
            if name == "img_src":
                continue
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["placeholder"] = field.label


def book_list(request):
    """ 小说列表 """

    search_text = request.GET.get("search_text", "")
    # 查找满足条件的数据
    # queryset = models.Book.objects.filter(**data_dict).order_by('-id')
    queryset = models.Book.objects.filter(
        Q(book_name__contains=search_text) | Q(author__contains=search_text) |
        Q(category__contains=search_text) | Q(channel__contains=search_text)
    )

    # 实例化分页对象设置每页显示5条数据
    page_object = Pagination(request, queryset, page_size=5)

    context = {
        'search_text': search_text,  # 搜索书名关键字
        'queryset': page_object.page_queryset,  # 分页完的数据
        "page_string": page_object.html(),  # 生成页码
    }

    return render(request, 'book_list.html', context)


def book_add(request):
    """ 添加书籍 """
    if request.method == 'GET':
        form = BookModelForm()
        return render(request, 'book_add.html', {'form': form})

    form = BookModelForm(data=request.POST, files=request.FILES)

    # 进行Form校验如果校验成功则保存到数据库
    if form.is_valid():
        # 对于文件自动保存，字段和上传路径写入到数据库
        form.save()
        return redirect('/book/list/')  # 重定向回原页面

    # 验证失败返回错误信息
    return render(request, 'book_add.html', {'form': form})


def book_edit(request, book_id):
    """ 编辑书籍信息 """

    # 根据id找到那行数据对象
    row_object = models.Book.objects.filter(id=book_id).first()
    if not row_object:
        return redirect('/book/list/')

    # 获得当前文件所在路径（上传保存的文件）
    media_path = os.path.join("media", row_object.img_src.name)

    if request.method == 'GET':
        # 显示当前行数据
        form = BookModelForm(instance=row_object)
        return render(request, 'book_edit.html', {'form': form})

    # 验证成功更新当前行数据信息
    form = BookModelForm(instance=row_object, data=request.POST, files=request.FILES)
    if form.is_valid():
        # 原文件存在则删除原文件
        if os.path.exists(media_path):
            # 不修改图片时不删除图片
            if not form.cleaned_data['img_src'].name.startswith('book/'):
                os.remove(media_path)  # 删除图片

        # 对于文件自动保存，字段和上传路径写入到数据库
        form.save()
        return redirect('/book/list/')

    # 验证失败返回错误信息
    return render(request, 'book_edit.html', {'form': form})


def book_delete(request, book_id):
    """ 删除书籍 """

    # 根据id找到那行数据对象
    row_object = models.Book.objects.filter(id=book_id).first()
    if not row_object:
        return redirect('/book/list/')

    # 获得当前文件所在路径（上传保存的文件）
    media_path = os.path.join("media", row_object.img_src.name)

    # 根据id删除数据
    models.Book.objects.filter(id=book_id).delete()

    # 文件存在则删除文件
    if os.path.exists(media_path):
        os.remove(media_path)

    return redirect('/book/list/')
