from dataclasses import dataclass

@dataclass(frozen=True)
class RAGConfig:
    ARTICLE_1: str = "overview"
    ARTICLE_2: str = "symptoms-causes"
    ARTICLE_3: str = "diagnosis-tests"
    ARTICLE_4: str = "management-treatment"
    ARTICLE_5: str = "outlook-prognosis"
    ARTICLE_6: str = "prevention"

    COLLECTION: str = "pterygium_collection"

CONFIG = RAGConfig()
