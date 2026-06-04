import tkinter as tk # для создания окон и кнопок
from tkinter import filedialog # сохранение файла

import pandas as pd # для работы с csv


# построение графиков
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# цвет
import seaborn as sns
sns.set_theme(style="whitegrid")
COLOR = "#ff69b4"


DATA_FILE = "data_variant_51.csv"


# берем весь файл
df = pd.read_csv(DATA_FILE)

# первые 5 строк (для проверки) + кол-во строк, столбцов и тип данных
print(df.head())
print(df.info())



# предобработка данных
def preprocess_data(df):
    df_work = df.copy()

    # удаление пропусков
    df_work = df_work.dropna()

    # удаление некорректных значений (только положительные)
    df_work = df_work[df_work["bit"] >= 0]
    df_work = df_work[df_work["drops"] >= 0]
    df_work = df_work[df_work["eng"] >= 0]

    # НОВЫЙ ПРИЗНАК
    # (чем выше битрейт/выше вовлеченность, тем выше качество)
    # (чем больше потери пакетов, тем ниже качество)
    df_work["quality_score"] = (
        df_work["bit"] *
        df_work["eng"] /
        (df_work["drops"] + 1)
    )

    # группировка по аудитории
    df_work["viewer_group"] = pd.cut(
        df_work["viewers"],
        bins=[0, 10, 20, 30, 40, 50],
        labels=[
            "Очень мало",
            "Мало",
            "Средне",
            "Много",
            "Очень много"
        ]
    )

    return df_work



# ЛИНЕЙНЫЙ ГРАФИК (среднее кол-во зрителей для каждого канала)
def draw_line(ax, df):
    temp = (
        df.groupby("ch_id")["viewers"]
        .mean()
        .reset_index()
    )

    # построение линии
    sns.lineplot(
        data=temp,
        x="ch_id",
        y="viewers",
        color=COLOR,
        linewidth=3,
        ax=ax
    )

    ax.set_title("Среднее число зрителей")



# СТОЛБЧАТАЯ ДИАГРАММА (средняя вовлеченность по каналам)
def draw_bar(ax, df):
    temp = (
        df.groupby("ch_id")["eng"]
        .mean()
        .reset_index()
    )

    # построение столбцов
    sns.barplot(
        data=temp,
        x="ch_id",
        y="eng",
        color=COLOR,
        ax=ax
    )

    ax.tick_params(axis='x', labelsize=6)
    ax.tick_params(axis='x', rotation=90)

    ax.set_title("Средняя вовлечённость по каналам")



# ДИАГРАММА РАССЕЯНИЯ (битрейт и вовлеченность)
def draw_scatter(ax, df):

    # построение точек
    sns.scatterplot(
        data=df.sample(min(3000, len(df))),
        x="bit",
        y="eng",
        color=COLOR,
        ax=ax
    )

    ax.set_title("Битрейт и вовлечённость")



# ТЕПЛОВАЯ КАРТА (корреляционная матрица)
def draw_heatmap(ax, df):

    corr = df[
        [
            "viewers",
            "bit",
            "drops",
            "eng",
            "quality_score"
        ]
    ].corr()

    # построение прямоугольников
    sns.heatmap(
        corr,
        annot=True,
        cmap="RdPu",
        ax=ax
    )

    ax.set_title("Корреляционная матрица")


df_work = preprocess_data(df)

# данные после фильтрации
current_df = df_work



# ИНТЕРФЕЙС

root = tk.Tk()
root.title("Дашборд видеостриминга. Вариант 51")
root.geometry("1200x800")

# панель кнопок
toolbar = tk.Frame(root)
toolbar.pack(side=tk.TOP, fill=tk.X)

# график
figure = plt.Figure(figsize=(10, 6))
canvas = FigureCanvasTkAgg(
    figure,
    master=root
)

canvas.get_tk_widget().pack(
    side=tk.TOP,
    fill=tk.BOTH,
    expand=True
)



# КНОПКИ УПРАВЛЕНИЯ

def show_line():
    figure.clear()
    ax = figure.add_subplot(111)
    draw_line(ax, current_df)
    canvas.draw()


def show_bar():
    figure.clear()
    ax = figure.add_subplot(111)
    draw_bar(ax, current_df)
    canvas.draw()


def show_scatter():
    figure.clear()
    ax = figure.add_subplot(111)
    draw_scatter(ax, current_df)
    canvas.draw()


def show_heatmap():
    figure.clear()
    ax = figure.add_subplot(111)
    draw_heatmap(ax, current_df)
    canvas.draw()


# ФИЛЬТР (только записи, где зрителей больше 25)

def apply_filter():
    global current_df

    current_df = df_work[df_work["viewers"] > 25]

    figure.clear()
    ax = figure.add_subplot(111)
    draw_line(ax, current_df)
    canvas.draw()


# СБРОС ФИЛЬТРА

def reset_filter():
    global current_df

    current_df = df_work

    figure.clear()
    ax = figure.add_subplot(111)
    draw_line(ax, current_df)
    canvas.draw()


# ЭКСПОРТ ГРАФИКА

def export_plot():

    filename = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG files", "*.png")]
    )

    if filename:
        figure.savefig(
            filename,
            dpi=300,
            bbox_inches="tight"
        )


tk.Button(
    toolbar,
    text="Линейный",
    command=show_line
).pack(side=tk.LEFT, padx=5)

tk.Button(
    toolbar,
    text="Столбчатый",
    command=show_bar
).pack(side=tk.LEFT, padx=5)

tk.Button(
    toolbar,
    text="Scatter",
    command=show_scatter
).pack(side=tk.LEFT, padx=5)

tk.Button(
    toolbar,
    text="Heatmap",
    command=show_heatmap
).pack(side=tk.LEFT, padx=5)

tk.Button(
    toolbar,
    text="Фильтр viewers > 25",
    command=apply_filter
).pack(side=tk.LEFT, padx=5)

tk.Button(
    toolbar,
    text="Сброс фильтра",
    command=reset_filter
).pack(side=tk.LEFT, padx=5)

tk.Button(
    toolbar,
    text="Экспорт PNG",
    command=export_plot
).pack(side=tk.LEFT, padx=5)


# запуск программы

show_line()
root.mainloop()