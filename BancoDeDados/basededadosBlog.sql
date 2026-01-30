-- Criação das Tabelas
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100),
    email VARCHAR(100) UNIQUE
);

CREATE TABLE categorias (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(50) UNIQUE
);

CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(200),
    conteudo TEXT,
    usuario_id INT REFERENCES usuarios(id),
    categoria_id INT REFERENCES categorias(id),
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Logs para a Trigger
CREATE TABLE logs_posts (
    id SERIAL PRIMARY KEY,
    mensagem VARCHAR(255),
    data_log TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 1. FUNCTION: Conta quantos posts um usuário tem
CREATE OR REPLACE FUNCTION contar_posts_usuario(u_id INT) 
RETURNS INT AS $$
DECLARE
    total INT;
BEGIN
    SELECT COUNT(*) INTO total FROM posts WHERE usuario_id = u_id;
    RETURN total;
END;
$$ LANGUAGE plpgsql;

-- PROCEDURE: Cria uma categoria nova (encapsulando o Insert)
CREATE OR REPLACE PROCEDURE criar_categoria_proc(nome_cat VARCHAR)
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO categorias (nome) VALUES (nome_cat);
END;
$$;

-- 3. TRIGGER: Registra log sempre que um post é deletado
CREATE OR REPLACE FUNCTION log_delete_post_func() 
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO logs_posts (mensagem) 
    VALUES ('Post deletado com ID: ' || OLD.id);
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_delete_post
AFTER DELETE ON posts
FOR EACH ROW
EXECUTE FUNCTION log_delete_post_func();