from dataclasses import dataclass


@dataclass
class SchemaInfo:
    query: str
    columns: dict


def load_schema() -> SchemaInfo:
    return SchemaInfo(query=query, columns=columns)
