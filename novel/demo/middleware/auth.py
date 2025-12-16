from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin


class AuthMiddleware(MiddlewareMixin):

    def process_request(self, request):
        # 排除不需要登录就能访问的页面（request.path_info 获取当前用户请求的url）
        if request.path_info in ["/login/", "/image/captcha/", "/register/"] or request.path_info.startswith("/admin/"):
            return None  # 方法中没有返回值，继续向后走

        # 获取当前访问的用户的session信息，如果能得到，说明已经登录过，可以继续向后走
        info_dict = request.session.get('info')
        if info_dict:
            return None  # 方法中没有返回值，继续向后走

        # 没有登录过，重新回到登录页面
        return redirect("/login/")
