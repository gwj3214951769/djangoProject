import re
import os
from io import BytesIO

from django import forms
from django.core.exceptions import ValidationError
from django.shortcuts import render, HttpResponse, redirect

from demo import models
from demo.utils.captcha import check_code


# 用户登录ModelForm
class LoginModelForm(forms.ModelForm):
    captcha = forms.CharField(
        label="验证码",
        widget=forms.TextInput,
        required=True,
    )

    class Meta:
        model = models.User
        fields = ['username', 'password']
        widgets = {
            'password': forms.PasswordInput(render_value=True),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 循环ModelForm中的所有字段，给每个字段的插件设置CSS样式
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["placeholder"] = field.label


# 用户注册ModelForm
class RegisterModelForm(forms.ModelForm):
    confirm_password = forms.CharField(
        label="确认密码",
        widget=forms.PasswordInput(render_value=True)
    )

    class Meta:
        model = models.User
        fields = ['username', 'email', 'mobile', 'password']
        widgets = {
            'password': forms.PasswordInput(render_value=True),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 循环ModelForm中的所有字段，给每个字段的插件设置CSS样式
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["placeholder"] = field.label

    def clean_confirm_password(self):
        password = self.cleaned_data.get('password')
        confirm_password = self.cleaned_data.get('confirm_password')
        if confirm_password != password:
            raise ValidationError("密码不一致！")
        return confirm_password

    def clean_username(self):
        username = self.cleaned_data.get('username').strip()
        exists = models.User.objects.filter(username=username).exists()
        if exists:
            raise ValidationError("用户名已被注册！")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email').strip()
        exists = models.User.objects.filter(email=email).exists()
        if exists:
            raise ValidationError("邮箱已被注册！")
        return email

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if not mobile.isdecimal():
            raise ValidationError("手机号必须为纯数字！")

        if len(mobile) != 11:
            raise ValidationError("手机号应为11位数字！")

        pattern = r"^1[3-9]\d{9}$"
        if not re.match(pattern, mobile):
            raise ValidationError("手机号格式错误！")

        exits = models.User.objects.filter(mobile=mobile).exists()
        if exits:
            raise ValidationError("手机号已被注册！")

        return mobile


# 用户信息修改ModelForm
class UserEditModelForm(forms.ModelForm):
    class Meta:
        model = models.User
        # fields = "__all__"
        exclude = ['password']
        # widgets = {
        #     'password': forms.PasswordInput(render_value=True),
        # }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 循环ModelForm中的所有字段，给每个字段的插件设置CSS样式
        for name, field in self.fields.items():
            if name == "image":
                continue
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["placeholder"] = field.label

    def clean_username(self):
        username = self.cleaned_data.get('username').strip()
        exists = models.User.objects.filter(username=username).exclude(pk=self.instance.pk).exists()
        if exists:
            raise ValidationError("用户名已被占用，请换一个")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email').strip()
        exists = models.User.objects.filter(email=email).exclude(pk=self.instance.pk).exists()
        if exists:
            raise ValidationError("邮箱已被注册，请换一个")
        return email

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if not mobile.isdecimal():
            raise ValidationError("手机号必须为纯数字！")
        if len(mobile) != 11:
            raise ValidationError("手机号应为11位数字！")

        pattern = r"^1[3-9]\d{9}$"
        if not re.match(pattern, mobile):
            raise ValidationError("手机号格式错误！")

        exits = models.User.objects.filter(mobile=mobile).exclude(pk=self.instance.pk).exists()
        if exits:
            raise ValidationError("手机号已被使用")

        return mobile


def login(request):
    """ 用户登录 """
    if request.method == 'GET':
        form = LoginModelForm()
        return render(request, 'login.html', {'form': form})

    remember = request.POST.get('remember')
    form = LoginModelForm(request.POST)
    if form.is_valid():
        # {'username': 'aaa', 'password': '123', 'captcha': 'vrpxf'}
        # print(form.cleaned_data)
        input_captcha = form.cleaned_data.pop('captcha')
        captcha = request.session.get('image_captcha', '')
        if input_captcha.upper() != captcha.upper():
            form.add_error('captcha', '验证码错误')
            return render(request, 'login.html', {'form': form})

        # 验证码正确时去数据库校验用户名和密码是否正确
        user_object = models.User.objects.filter(**form.cleaned_data).first()
        if not user_object:
            form.add_error("password", "用户名或密码错误")
            return render(request, 'login.html', {'form': form})

        image = user_object.image.url if user_object.image else ""
        # 用户名密码正确
        # 网站生成随机字符串；写到浏览器的cookie中；再写入到session中；
        request.session['info'] = {'id': user_object.id, 'name': user_object.username, 'image': image}
        if not remember:
            # 没有勾选记住我 浏览器关闭时session过期
            request.session.set_expiry(0)
        else:
            # 勾选记住我session保存7天（7天免登录）
            request.session.set_expiry(60 * 60 * 24 * 7)
        return redirect('/home/')

    # 验证失败返回登录页并显示错误
    return render(request, 'login.html', {'form': form})


def image_captcha(request):
    """ 生成图片验证码 """

    # 调用pillow函数，生成图片
    img, code_string = check_code()

    # 写入到自己的session中（以便于后续获取验证码再进行校验）
    request.session['image_captcha'] = code_string
    # 给session设置60s超时，60秒后验证码失效
    request.session.set_expiry(60)
    # print(code_string)

    # 图片写入内存中
    stream = BytesIO()
    img.save(stream, 'png')
    return HttpResponse(stream.getvalue())


def logout(request):
    """ 用户注销 """
    request.session.clear()
    return redirect('/login/')


def register(request):
    """ 用户注册 """
    if request.method == 'GET':
        form = RegisterModelForm()
        return render(request, 'register.html', {'form': form})

    print(request.POST)
    form = RegisterModelForm(data=request.POST)
    if form.is_valid():
        form.save()
        return redirect('/login/')

    return render(request, 'register.html', {'form': form})


def user_edit(request):
    """ 用户信息修改 """
    user_id = request.session['info']['id']
    row_object = models.User.objects.filter(id=user_id).first()
    image_path = row_object.image.name if row_object.image else ''

    # 获得当前图片所在路径（上传保存的图片）
    media_path = os.path.join("media", image_path)
    if request.method == 'GET':
        form = UserEditModelForm(instance=row_object)
        return render(request, 'user_edit.html', {'form': form})

    form = UserEditModelForm(instance=row_object, data=request.POST, files=request.FILES)
    if form.is_valid():
        # print(form.cleaned_data)
        # 原文件存在则删除原文件
        if os.path.exists(media_path) and media_path != 'media\\':
            # 不修改图片时不删除图片
            if not str(form.cleaned_data['image']).startswith('avatar/'):
                os.remove(media_path)  # 删除图片
        form.save()

        # 修改后更新session
        user_object = models.User.objects.filter(id=user_id).first()
        image = user_object.image.url if user_object.image else ""
        request.session['info'] = {'id': user_object.id, 'name': user_object.username, 'image': image}
        return redirect('/home/')

    return render(request, 'user_edit.html', {'form': form})
