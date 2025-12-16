from django import forms
from django.shortcuts import render
from django.core.exceptions import ValidationError

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.tree import DecisionTreeRegressor

from demo import models



class PredictModelForm(forms.ModelForm):
    class Meta:
        model = models.Book
        fields = ['channel', 'category', 'state', 'word_count', 'reading_count', 'popularity_value']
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
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["placeholder"] = field.label

    def clean_category(self):
        category = self.cleaned_data['category']
        exists = models.Book.objects.filter(category=category).exists()
        if not exists:
            raise ValidationError("类别不存在")
        return category

    def clean_word_count(self):
        word_count = self.cleaned_data['word_count']
        if word_count <= 0:
            raise ValidationError("字数必须大于0")
        return word_count

    def clean_reading_count(self):
        reading_count = self.cleaned_data['reading_count']
        if reading_count <= 0:
            raise ValidationError("阅读量必须大于0")
        return reading_count

    def clean_popularity_value(self):
        popularity_value = self.cleaned_data['popularity_value']
        if popularity_value <= 0:
            raise ValidationError("累计人气值必须大于0")
        return popularity_value


def data_predict():
    queryset = models.Book.objects.all().values()
    df = pd.DataFrame.from_records(queryset)
    col_cate = ['channel', 'category', 'state']  # 分类特征

    # LabelEncode编码方式 对分类变量编码
    label_encoders = {}  # 存储每个分类特征的标签编码器，以便后续使用
    for k in col_cate:
        le = LabelEncoder()
        df[k] = le.fit_transform(df[k])
        label_encoders[k] = le  # 保存编码器

    # 特征选择
    df = df[['channel', 'category', 'state', 'word_count', 'reading_count', 'popularity_value', 'rating']]

    # 计算相关系数矩阵（目前数据集中变量之间的相关系数）
    corr = df.corr()
    # print(corr)

    # 热力图相关数据
    corr_data = {
        'columns': corr.columns.tolist(),
        'values': corr.values.tolist()
    }

    X = df.iloc[:, 0:6].values
    y = df.iloc[:, [6]].values

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.05, random_state=2021)

    # 训练模型 使用决策树回归
    regressor = DecisionTreeRegressor(
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=10,
        max_features=None,
        random_state=2021
    )
    regressor.fit(X_train, y_train)

    # 预测测试集并保留一位小数
    y_pred = np.round(regressor.predict(X_test), 1)

    # 视图函数中
    sample_step = max(1, len(y_test) // 100)  # 设置抽样步长 确保小于200个点
    sampled_indices = range(0, len(y_test), sample_step)  # 生成抽样索引

    # 计算趋势线（使用抽样后的数据）
    x_trend = np.arange(len(sampled_indices))
    sampled_actual = y_test.flatten()[sampled_indices]
    sampled_pred = y_pred.flatten()[sampled_indices]
    # print(x_trend)

    # 多项式拟合趋势线（1次多项式=线性趋势）
    coeff_actual = np.polyfit(x_trend, sampled_actual, 1)  # 使用最小二乘法对 sampled_actual 数据进行一阶多项式（线性）拟合。
    trend_actual = np.polyval(coeff_actual, x_trend).tolist()  # 根据拟合系数 coeff_actual，计算 x_trend 对应的趋势值。
    # print(coeff_actual) # 拟合后的系数数组 [斜率, 截距]

    coeff_pred = np.polyfit(x_trend, sampled_pred, 1)
    trend_pred = np.polyval(coeff_pred, x_trend).tolist()

    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    # 真实值与预测值对比图表数据
    chart_data = {
        'actual': y_test.flatten()[sampled_indices].tolist(),  # 真实值 flatten()扁平化
        'predicted': y_pred.flatten()[sampled_indices].tolist(),  # 预测值
        'indices': list(sampled_indices),  # 使用抽样后的索引
        'trend_actual': trend_actual,
        'trend_pred': trend_pred,
        'metrics': {
            'mae': round(mae, 2),
            'mse': round(mse, 2),
            'r2': round(r2, 2)
        }
    }
    return chart_data, corr_data, label_encoders, regressor, col_cate


def predict(request):
    """ 小说评分预测 """
    chart_data, corr_data, label_encoders, regressor, col_cate = data_predict()
    if request.method == 'GET':
        form = PredictModelForm()
        return render(request, 'predict.html', {
            'form': form,
            'chart_data': chart_data,  # 真实值与预测值对比图表数据
            'corr_data': corr_data  # 热力图相关数据
        })

    form = PredictModelForm(data=request.POST)
    if form.is_valid():
        # print(form.cleaned_data)
        # 将需要预测的数据转换为DataFrame
        predict_df = pd.DataFrame([form.cleaned_data])  # 预测数据form.cleaned_data

        # 对分类特征应用相同的标签编码
        for k in col_cate:
            # 使用训练数据拟合的相同编码器
            predict_df[k] = label_encoders[k].transform(predict_df[k])

        # 选择与训练时相同的特征和顺序
        predict_features = predict_df[
            ['channel', 'category', 'state', 'word_count', 'reading_count', 'popularity_value']].values

        # 进行预测
        predicted_rating = regressor.predict(predict_features)
        predicted_rating = round(predicted_rating[0], 1)  # 保留一位小数

        return render(request, 'predict.html', {
            'form': form,
            'chart_data': chart_data,  # 真实值与预测值对比图表数据
            'corr_data': corr_data,  # 热力图相关数据
            'predicted_rating': predicted_rating,  # 预测结果
        })

    return render(request, 'predict.html', {
        'form': form,
        'chart_data': chart_data,  # 真实值与预测值对比图表数据
        'corr_data': corr_data,  # 热力图相关数据
    })
