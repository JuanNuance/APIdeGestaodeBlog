from typing import Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import text


class BlogDAO:
    def __init__(self, db: Session):
        self.db = db

    # --- USUARIO (CRUD Básico) ---
    def criar_usuario(self, nome: str, email: str):
        # Inserção padrão via SQL
        query = text("INSERT INTO usuarios (nome, email) VALUES (:nome, :email) RETURNING id")
        result = self.db.execute(query, {"nome": nome, "email": email})
        self.db.commit()
        return result.fetchone()[0]

    def listar_usuarios(self):
        query = text("SELECT * FROM usuarios")
        result = self.db.execute(query).fetchall()
        return [dict(row._mapping) for row in result]

    def atualizar_usuario(self, usuario_id: int, nome: Optional[str] = None, email: Optional[str] = None) -> Optional[Dict]:
        """Atualiza campos (nome/email) do usuário especificado e retorna o registro atualizado.

        Se nenhum campo for passado, retorna None. Retorna None também se o usuário não existir.
        """
        fields = []
        params = {"id": usuario_id}
        if nome is not None:
            fields.append("nome = :nome")
            params["nome"] = nome
        if email is not None:
            fields.append("email = :email")
            params["email"] = email

        if not fields:
            return None

        query = text(f"UPDATE usuarios SET {', '.join(fields)} WHERE id = :id RETURNING id, nome, email")
        result = self.db.execute(query, params)
        self.db.commit()
        row = result.fetchone()
        if row:
            return dict(row._mapping)
        return None

    # --- CATEGORIA (Usa a PROCEDURE) ---
    def criar_categoria_via_procedure(self, nome: str):
        # Chamando a Stored Procedure criada no SQL
        self.db.execute(text("CALL criar_categoria_proc(:nome)"), {"nome": nome})
        self.db.commit()
        return {"message": f"Categoria '{nome}' criada via procedure."}
    
    def listar_categorias(self):
        result = self.db.execute(text("SELECT * FROM categorias")).fetchall()
        return [dict(row._mapping) for row in result]

    # --- POSTS (CRUD + Trigger automática no Delete) ---
    def criar_post(self, titulo: str, conteudo: str, uid: int, cid: int):
        query = text("""
            INSERT INTO posts (titulo, conteudo, usuario_id, categoria_id) 
            VALUES (:t, :c, :uid, :cid) RETURNING id
        """)
        result = self.db.execute(query, {"t": titulo, "c": conteudo, "uid": uid, "cid": cid})
        self.db.commit()
        return result.fetchone()[0]

    def deletar_post(self, post_id: int):
        # Ao deletar, a TRIGGER do banco será disparada automaticamente
        query = text("DELETE FROM posts WHERE id = :pid")
        self.db.execute(query, {"pid": post_id})
        self.db.commit()
        return {"message": "Post deletado (Trigger de log acionada no banco)."}

    def listar_posts(self):
        # Join simples para mostrar nomes em vez de apenas IDs
        query = text("""
            SELECT p.id, p.titulo, u.nome as autor, c.nome as categoria 
            FROM posts p
            JOIN usuarios u ON p.usuario_id = u.id
            JOIN categorias c ON p.categoria_id = c.id
        """)
        result = self.db.execute(query).fetchall()
        return [dict(row._mapping) for row in result]

    # --- ESTATÍSTICA (Usa a FUNCTION) ---
    def contar_posts_usuario(self, usuario_id: int):
        # Chamando a Function criada no SQL
        query = text("SELECT contar_posts_usuario(:uid)")
        result = self.db.execute(query, {"uid": usuario_id}).scalar()
        return {"usuario_id": usuario_id, "total_posts": result}
