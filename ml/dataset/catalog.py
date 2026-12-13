from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    code: str
    name: str
    category: str


BAGUETTES = "Багеты"
BREAD = "Хлеб"
PASTRY = "Выпечка"
DESSERTS = "Десерты"
SANDWICHES = "Сэндвичи"
DRINKS = "Напитки"

PRODUCTS: dict[str, Product] = {
    "TRADITIONAL BAGUETTE": Product("baguette_tradition", "Багет «Традиция»", BAGUETTES),
    "BANETTE": Product("banette", "Багет «Банет»", BAGUETTES),
    "BAGUETTE": Product("baguette", "Багет классический", BAGUETTES),
    "CEREAL BAGUETTE": Product("baguette_cereal", "Багет со злаками", BAGUETTES),
    "FICELLE": Product("ficelle", "Тонкий багет «Фицель»", BAGUETTES),
    "BANETTINE": Product("banettine", "Маленький банет", BAGUETTES),
    "DEMI BAGUETTE": Product("baguette_half", "Половина багета", BAGUETTES),
    "BAGUETTE GRAINE": Product("baguette_seeds", "Багет с семенами", BAGUETTES),
    "SPECIAL BREAD": Product("bread_special", "Хлеб фирменный", BREAD),
    "BOULE 400G": Product("boule_400", "Круглый хлеб 400 г", BREAD),
    "BOULE 200G": Product("boule_200", "Круглый хлеб 200 г", BREAD),
    "CAMPAGNE": Product("bread_campagne", "Деревенский хлеб", BREAD),
    "COMPLET": Product("bread_wholegrain", "Цельнозерновой хлеб", BREAD),
    "MOISSON": Product("bread_moisson", "Хлеб «Муассон»", BREAD),
    "PAIN BANETTE": Product("bread_banette", "Хлеб «Банет»", BREAD),
    "PAIN": Product("bread_white", "Хлеб пшеничный", BREAD),
    "QUIM BREAD": Product("bread_quim", "Хлеб «Квим»", BREAD),
    "SEIGLE": Product("bread_rye", "Ржаной хлеб", BREAD),
    "VIK BREAD": Product("bread_vik", "Хлеб «Вик»", BREAD),
    "CROISSANT": Product("croissant", "Круассан", PASTRY),
    "PAIN AU CHOCOLAT": Product("pain_chocolat", "Булочка с шоколадом", PASTRY),
    "PAIN AUX RAISINS": Product("pain_raisins", "Улитка с изюмом", PASTRY),
    "CROISSANT AMANDES": Product("croissant_almond", "Миндальный круассан", PASTRY),
    "CHAUSSON AUX POMMES": Product("chausson_apple", "Слойка с яблоками", PASTRY),
    "PAIN CHOCO AMANDES": Product("pain_chocolat_almond", "Булочка с шоколадом и миндалём", PASTRY),
    "KOUIGN AMANN": Product("kouign_amann", "Куинь-аман", PASTRY),
    "BRIOCHE": Product("brioche", "Бриошь", PASTRY),
    "TARTELETTE": Product("tartelette", "Тарталетка", DESSERTS),
    "COOKIE": Product("cookie", "Печенье", DESSERTS),
    "ECLAIR": Product("eclair", "Эклер", DESSERTS),
    "GRAND FAR BRETON": Product("far_breton", "Бретонский пирог «Фар»", DESSERTS),
    "PARIS BREST": Product("paris_brest", "Пирожное «Париж — Брест»", DESSERTS),
    "FINANCIER X5": Product("financier_5", "Пирожные «Финансье», 5 шт.", DESSERTS),
    "FLAN": Product("flan", "Флан", DESSERTS),
    "FORMULE SANDWICH": Product("sandwich_menu", "Комплекс с сэндвичем", SANDWICHES),
    "SANDWICH COMPLET": Product("sandwich_complet", "Сэндвич «Комплет»", SANDWICHES),
    "SAND JB EMMENTAL": Product("sandwich_ham_cheese", "Сэндвич с ветчиной и сыром", SANDWICHES),
    "CAFE OU EAU": Product("coffee_or_water", "Кофе или вода", DRINKS),
    "BOISSON 33CL": Product("drink_33", "Напиток 0,33 л", DRINKS),
}

SERVICE_ARTICLES: frozenset[str] = frozenset({"COUPE", "TRAITEUR", ".", "ARTICLE 295"})
SERVICE_PREFIXES: tuple[str, ...] = ("DIVERS",)


def is_service(article: str) -> bool:
    return article in SERVICE_ARTICLES or article.startswith(SERVICE_PREFIXES)


def product_for(article: str) -> Product:
    if article not in PRODUCTS:
        raise KeyError(
            f"Для товара «{article}» нет перевода в ml/data/catalog.py. "
            "Добавьте его в справочник PRODUCTS и запустите подготовку снова."
        )
    return PRODUCTS[article]
