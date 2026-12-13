import nbformat as nbf

CELLS: tuple[tuple[str, str], ...] = (
    (
        "markdown",
        (
            "# Прогноз спроса пекарни нейросетью GRU\n"
            "\n"
            "Автор: Кеньереш Кристиан. Тема: Автоматизация управления заказами "
            "предприятия общественного питания с прогнозированием спроса на основе "
            "методов глубокого обучения.\n"
            "\n"
            "Тетрадь повторяет полный цикл: загрузка настоящих данных, очистка, "
            "анализ, разбиение, обучение, подбор параметров, проверка на тесте и "
            "улучшение модели «до / после»."
        ),
    ),
    (
        "code",
        (
            "import os\n"
            "import subprocess\n"
            "import sys\n"
            "from pathlib import Path\n"
            "\n"
            "REPO_URL = ''\n"
            "IN_COLAB = 'google.colab' in sys.modules\n"
            "if IN_COLAB:\n"
            "    if not REPO_URL:\n"
            "        raise ValueError('Укажите адрес репозитория в REPO_URL и "
            "запустите ячейку снова.')\n"
            "    if not Path('pos-system').exists():\n"
            "        subprocess.run(['git', 'clone', REPO_URL, 'pos-system'], "
            "check=True)\n"
            "    os.chdir('pos-system')\n"
            "elif Path.cwd().name == 'notebooks':\n"
            "    os.chdir(Path.cwd().parent)\n"
            "print('Рабочая папка:', Path.cwd())"
        ),
    ),
    (
        "code",
        (
            "if IN_COLAB:\n"
            "    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-r', "
            "'requirements.txt'], check=True)"
        ),
    ),
    (
        "markdown",
        (
            "## Данные\n"
            "\n"
            "Набор «French bakery daily sales» — настоящие чеки французской пекарни "
            "за 2021-01-02 … 2022-09-30 (дата, время, номер чека, товар, количество, "
            "цена). Архив скачивается по прямой ссылке.\n"
            "\n"
            "Очистка: удаляются служебные позиции (нарезка хлеба COUPE, «разное», "
            "обслуживание) и строки с нулевой ценой; возвраты (отрицательное "
            "количество) вычитаются из продаж того же дня; остаются 28 товаров с "
            "наибольшим объёмом, продававшиеся весь период. Дни, когда пекарня "
            "закрыта, — настоящие нули и отмечены флагом `closed`."
        ),
    ),
    (
        "code",
        (
            "import json\n"
            "from ml.dataset.download import download\n"
            "from ml.dataset.prepare import prepare\n"
            "\n"
            "download()\n"
            "source = prepare()\n"
            "print(json.dumps({k: v for k, v in source.items() if k != "
            "'articles_kept'}, ensure_ascii=False, indent=1))"
        ),
    ),
    (
        "code",
        (
            "import pandas as pd\n"
            "from IPython.display import Image, display\n"
            "from ml.features.loading import load_sales\n"
            "from ml.reporting import plots_data\n"
            "\n"
            "data = load_sales()\n"
            "display(pd.read_csv('ml/data/menu.csv'))\n"
            "Path('ml/artifacts/plots').mkdir(parents=True, exist_ok=True)\n"
            "plots_data.sales_overview(data, "
            "Path('ml/artifacts/plots/sales_overview.png'))\n"
            "plots_data.data_overview(data, "
            "Path('ml/artifacts/plots/data_overview.png'))\n"
            "display(Image('ml/artifacts/plots/sales_overview.png'))\n"
            "display(Image('ml/artifacts/plots/data_overview.png'))"
        ),
    ),
    (
        "markdown",
        (
            "## Разбиение\n"
            "\n"
            "Разбиение только по времени, без перемешивания: тест — последние 56 дней"
            " (8 недель), проверка — 56 дней перед ним, обучение — всё раньше. Так "
            "модель оценивается так же, как будет работать: прогнозирует будущее по "
            "прошлому. Масштаб продаж (среднее и разброс) считается только по "
            "обучающей части; ни одна цель обучающего окна не заходит в дни проверки "
            "и теста."
        ),
    ),
    (
        "code",
        (
            "from ml.features.split import split_days\n"
            "\n"
            "split = split_days(len(data.days))\n"
            "for name, part in (('обучение', split.train), ('проверка', "
            "split.validation), ('тест', split.test)):\n"
            "    print(f'{name}: {data.days[part.start].date()} — "
            "{data.days[part.stop - 1].date()}, {len(part)} дней')"
        ),
    ),
    (
        "markdown",
        (
            "## Модель, потеря и оптимизатор\n"
            "\n"
            "GRU (Gated Recurrent Unit, управляемый рекуррентный блок) — "
            "рекуррентная нейросеть: она читает ряд продаж день за днём и хранит "
            "состояние, в котором накапливает сведения о прошлых днях. Сеть GRU "
            "читает окно прошлых продаж всех 28 товаров и выдаёт продажи "
            "каждого товара на 7 дней вперёд. Потеря — среднеквадратичная ошибка "
            "(MSE) на стандартизованных продажах: каждый товар приведён к среднему 0 "
            "и разбросу 1, поэтому крупный багет не заглушает мелкие товары. "
            "Оптимизатор — Adam (адаптивный шаг для каждого веса). Эпоха — один "
            "полный проход по обучающей части. Ранняя остановка: "
            "обучение прекращается, если потеря на проверке не улучшается 10 эпох; "
            "берутся веса лучшей эпохи.\n"
            "\n"
            "Модель 1 — сеть только по окну продаж. Подбор параметров — сетка: окно "
            "{14, 28}, слоёв {1, 2}, размер {32, 64}, шаг {0,001; 0,003}; выбор по "
            "MAE на проверке. Модель 2 — одно изменение по разбору ошибок модели 1; "
            "принимается, только если лучше на проверке."
        ),
    ),
    (
        "code",
        ("from ml.training import train\n\ntrain.main()"),
    ),
    (
        "code",
        (
            "display(pd.read_csv('ml/artifacts/runs.csv'))\n"
            "display(Image('ml/artifacts/plots/learning_curve.png'))"
        ),
    ),
    (
        "markdown",
        (
            "## Результаты на тесте и улучшение «до / после»\n"
            "\n"
            "Тест — 8 непересекающихся блоков по 7 дней; каждый блок прогнозируется "
            "только по данным до его первого дня. Метрики: MAE, RMSE и WAPE (сумма "
            "модулей ошибок / сумма факта). Для сравнения — две простые модели: «как "
            "неделю назад» и скользящее среднее за 28 дней."
        ),
    ),
    (
        "code",
        (
            "metrics = json.loads(Path('ml/artifacts/metrics.json').read_text(encodin"
            "g='utf-8'))\n"
            "display(pd.DataFrame(metrics['models']))\n"
            "display(pd.DataFrame(metrics['scores']))\n"
            "print('Точность лучшей модели (100 − WAPE):', "
            "metrics['accuracy_percent'], '%')\n"
            "for name in ('model_comparison', 'before_after', 'forecast_vs_actual'):\n"
            "    display(Image(f'ml/artifacts/plots/{name}.png'))"
        ),
    ),
    (
        "markdown",
        (
            "## Второй шаг улучшения\n"
            "\n"
            "К модели 2 по очереди применяются три изменения, каждое сравнивается с "
            "ней только на проверке: потеря L1 (метрика WAPE считает модули ошибок, а"
            " MSE гонится за пиками багета), логарифм продаж log(1+x) с обратным "
            "exp(x)−1, среднее прогнозов 5 сетей с разными фиксированными зёрнами; "
            "затем — сочетание помогших. Лучшая попытка становится моделью 3, только "
            "если она лучше модели 2 на проверке; тест считается один раз для "
            "принятой модели."
        ),
    ),
    (
        "code",
        (
            "params3 = Path('ml/artifacts/model3/params.json')\n"
            "source3 = params3 if params3.exists() else "
            "Path('ml/artifacts/improvement2.json')\n"
            "display(pd.DataFrame(json.loads(source3.read_text(encoding='utf-"
            "8'))['attempts']))"
        ),
    ),
    (
        "markdown",
        (
            "## Третий шаг улучшения\n"
            "\n"
            "Сеть быстро переобучается, то есть запоминает обучающую часть: потеря "
            "на проверке перестаёт падать после 3–6-й эпохи у пяти сетей модели 3 и "
            "после 1–3-й у сетей размера 64 из сетки, а на обучающей части падает "
            "дальше. "
            "Причина: данных мало. Попытки, каждая против "
            "модели 3 только на проверке: (a) общая сеть по одному товару — окно "
            "продаж товара, календарь и вектор товара, каждая пара «товар × окно» — "
            "отдельная выборка; (b) продажи 7 и 14 дней назад и среднее 4 таких же "
            "дней недели; (c) регуляризация — dropout, затухание весов, размер 16, "
            "шаг 0,001, больше терпения; (d) лучшая из a–c как среднее 5 сетей. "
            "Принимается лучшая по проверке, тест считается один раз.\n"
            "\n"
            "Дополнительная метрика `weekly_wape` — WAPE недельных сумм по товару (8 "
            "блоков × 28 товаров): сколько штук заказать на неделю."
        ),
    ),
    (
        "code",
        (
            "params4 = Path('ml/artifacts/model4/params.json')\n"
            "source4 = params4 if params4.exists() else "
            "Path('ml/artifacts/improvement3.json')\n"
            "display(pd.DataFrame(json.loads(source4.read_text(encoding='utf-"
            "8'))['attempts']))"
        ),
    ),
    (
        "markdown",
        (
            "## Проверка воспроизводимости и применение\n"
            "\n"
            "`ml.evaluation.evaluate` загружает сохранённые модели `model1.pt` … "
            "`model4.pt` из файлов и заново считает метрики теста — они должны "
            "совпасть с сохранёнными. "
            "`ml.evaluation.predict` применяет модель из файла: прогноз на 7 дней "
            "после последнего дня данных (по умолчанию считается, что пекарня "
            "работает все 7 дней)."
        ),
    ),
    (
        "code",
        ("from ml.evaluation import evaluate\n\nevaluate.main()"),
    ),
    (
        "code",
        (
            "from ml.model.checkpoint import load_checkpoint\n"
            "from ml.evaluation.predict import forecast_frame\n"
            "import numpy as np\n"
            "\n"
            "trained, _ = load_checkpoint(Path(metrics['better_model']))\n"
            "forecast = forecast_frame(trained, data, np.zeros(7, dtype=bool))\n"
            "names = dict(zip(data.codes, data.names))\n"
            "display(forecast.assign(name=forecast['code'].map(names)).pivot(index='n"
            "ame', columns='day', values='qty'))"
        ),
    ),
    (
        "markdown",
        (
            "## Выводы\n"
            "\n"
            "- Модель 1 (только окно продаж): на тесте MAE 7,998, WAPE 35,89 % — "
            "почти как «как неделю назад» (MAE 8,024, WAPE 36,01 %).\n"
            "- Модель 2 (календарь дней окна и целевых дней): проверка 7,204 → 6,291;"
            " тест MAE 6,644, WAPE 29,82 %.\n"
            "- Модель 3 (среднее 5 сетей): проверка 5,740; тест MAE 6,462, WAPE 29,00"
            " %.\n"
            "- Модель 4 (общая сеть по одному товару, среднее 5 сетей): проверка "
            "4,573; тест MAE 5,169, RMSE 12,881, WAPE 23,20 %, точность 76,8 %; "
            "точность недельных сумм 84,08 %.\n"
            "- Числа выше — из запуска при подготовке тетради; после повторного "
            "запуска смотрите таблицы выше."
        ),
    ),
)


def build() -> None:
    make = {"markdown": nbf.v4.new_markdown_cell, "code": nbf.v4.new_code_cell}
    notebook = nbf.v4.new_notebook(
        cells=[make[kind](source) for kind, source in CELLS],
        metadata={
            "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
            "language_info": {"name": "python"},
        },
    )
    nbf.write(notebook, "notebooks/forecast.ipynb")


if __name__ == "__main__":
    build()
