from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length

class InventoryItemForm(FlaskForm):
    name = StringField('Ürün Adı', validators=[
        DataRequired(message='Ürün adı gereklidir.'),
        Length(max=100, message='Ürün adı en fazla 100 karakter olabilir.')
    ])
    description = TextAreaField('Açıklama')
    category_id = SelectField('Kategori', coerce=int, validators=[DataRequired(message='Kategori seçimi gereklidir.')])
    quantity = IntegerField('Stok Miktarı', validators=[
        DataRequired(message='Stok miktarı gereklidir.'),
        NumberRange(min=0, message='Stok miktarı negatif olamaz.')
    ])
    critical_stock_level = IntegerField('Kritik Stok Seviyesi', validators=[
        DataRequired(message='Kritik stok seviyesi gereklidir.'),
        NumberRange(min=0, message='Kritik stok seviyesi negatif olamaz.')
    ])
    location = StringField('Konum / Depo', validators=[
        Length(max=100, message='Konum adı en fazla 100 karakter olabilir.')
    ])
    submit = SubmitField('Kaydet')

class CategoryForm(FlaskForm):
    name = StringField('Kategori Adı', validators=[
        DataRequired(message='Kategori adı gereklidir.'),
        Length(max=100, message='Kategori adı en fazla 100 karakter olabilir.')
    ])
    description = TextAreaField('Açıklama')
    submit = SubmitField('Kategori Ekle')
