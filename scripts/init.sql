-- 初始化数据库脚本

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS rag_db;

-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- 创建索引优化函数
CREATE OR REPLACE FUNCTION create_indexes()
RETURNS void AS $$
BEGIN
    -- 用户表索引
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'users' AND indexname = 'idx_users_username') THEN
        CREATE INDEX idx_users_username ON users(username);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'users' AND indexname = 'idx_users_email') THEN
        CREATE INDEX idx_users_email ON users(email);
    END IF;
    
    -- 知识库表索引
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'knowledge_bases' AND indexname = 'idx_kb_owner_id') THEN
        CREATE INDEX idx_kb_owner_id ON knowledge_bases(owner_id);
    END IF;
    
    -- 文档表索引
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'documents' AND indexname = 'idx_docs_kb_id') THEN
        CREATE INDEX idx_docs_kb_id ON documents(knowledge_base_id);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'documents' AND indexname = 'idx_docs_status') THEN
        CREATE INDEX idx_docs_status ON documents(status);
    END IF;
    
    -- 对话表索引
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'conversations' AND indexname = 'idx_conv_user_id') THEN
        CREATE INDEX idx_conv_user_id ON conversations(user_id);
    END IF;
    
    -- 消息表索引
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'messages' AND indexname = 'idx_msg_conv_id') THEN
        CREATE INDEX idx_msg_conv_id ON messages(conversation_id);
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename = 'messages' AND indexname = 'idx_msg_created_at') THEN
        CREATE INDEX idx_msg_created_at ON messages(created_at);
    END IF;
END;
$$ LANGUAGE plpgsql;

-- 初始化触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建更新时间触发器的函数
CREATE OR REPLACE FUNCTION create_updated_at_triggers()
RETURNS void AS $$
BEGIN
    -- 为各表创建更新时间触发器
    DROP TRIGGER IF EXISTS update_users_updated_at ON users;
    CREATE TRIGGER update_users_updated_at
        BEFORE UPDATE ON users
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    
    DROP TRIGGER IF EXISTS update_knowledge_bases_updated_at ON knowledge_bases;
    CREATE TRIGGER update_knowledge_bases_updated_at
        BEFORE UPDATE ON knowledge_bases
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    
    DROP TRIGGER IF EXISTS update_documents_updated_at ON documents;
    CREATE TRIGGER update_documents_updated_at
        BEFORE UPDATE ON documents
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    
    DROP TRIGGER IF EXISTS update_conversations_updated_at ON conversations;
    CREATE TRIGGER update_conversations_updated_at
        BEFORE UPDATE ON conversations
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
END;
$$ LANGUAGE plpgsql;
