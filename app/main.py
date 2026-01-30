from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import UsuarioCreate, PostCreate, CategoriaCreate, UsuarioUpdate
from app.dao import BlogDAO
import uvicorn

app = FastAPI(title="Blog API com DAO e SPs")


@app.get("/", tags=["root"])
def read_root():
    return {"message": "Blog API com DAO e SPs", "status": "ok"}


@app.post("/usuarios/")
def criar_usuario(user: UsuarioCreate, db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    user_id = dao.criar_usuario(user.nome, user.email)
    return {"id": user_id, **user.dict()}


@app.get("/usuarios/")
def listar_usuarios(db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    return dao.listar_usuarios()


@app.patch("/usuarios/{usuario_id}")
def atualizar_usuario_route(usuario_id: int, payload: UsuarioUpdate, db: Session = Depends(get_db)):
 
    if payload.nome is None and payload.email is None:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar")

    dao = BlogDAO(db)
    updated = dao.atualizar_usuario(usuario_id, nome=payload.nome, email=payload.email)
    if updated is None:
        # pode ser 404 (não encontrado) ou 400 (nenhum campo) — já tratamos o 400 acima
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return updated

# --- Rotas Categoria (Procedure) ---
@app.post("/categorias/procedure")
def criar_categoria_proc(cat: CategoriaCreate, db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    return dao.criar_categoria_via_procedure(cat.nome)


@app.get("/categorias/")
def listar_categorias(db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    return dao.listar_categorias()

@app.post("/posts/")
def criar_post(post: PostCreate, db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    post_id = dao.criar_post(post.titulo, post.conteudo, post.usuario_id, post.categoria_id)
    return {"id": post_id, "message": "Post criado com sucesso"}


@app.get("/posts/")
def listar_posts(db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    return dao.listar_posts()


@app.delete("/posts/{post_id}")
def deletar_post(post_id: int, db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    return dao.deletar_post(post_id)

@app.get("/usuarios/{user_id}/contagem-posts")
def contar_posts(user_id: int, db: Session = Depends(get_db)):
    dao = BlogDAO(db)
    return dao.contar_posts_usuario(user_id)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
