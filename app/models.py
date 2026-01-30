from pydantic import BaseModel


class UsuarioCreate(BaseModel):
    nome: str
    email: str


class UsuarioUpdate(BaseModel):
    nome: str | None = None
    email: str | None = None


class PostCreate(BaseModel):
    titulo: str
    conteudo: str
    usuario_id: int
    categoria_id: int


class CategoriaCreate(BaseModel):
    nome: str
