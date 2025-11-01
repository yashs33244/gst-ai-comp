"""Reset database - drop all tables and recreate."""
import asyncio
from app.lib.database import get_engine, Base
from app.models import *  # Import all models to register them
from app.lib.logger import get_logger

logger = get_logger(__name__)


async def reset_database():
    """Drop all tables and recreate them."""
    try:
        from sqlalchemy import text
        
        engine = get_engine()
        async with engine.begin() as conn:
            logger.info("Dropping all tables with CASCADE...")
            # Drop all tables in public schema with CASCADE
            await conn.execute(text("""
                DO $$ DECLARE
                    r RECORD;
                BEGIN
                    FOR r IN (SELECT tablename FROM pg_tables WHERE schemaname = 'public') LOOP
                        EXECUTE 'DROP TABLE IF EXISTS ' || quote_ident(r.tablename) || ' CASCADE';
                    END LOOP;
                END $$;
            """))
            
            logger.info("Creating all tables...")
            await conn.run_sync(Base.metadata.create_all)
            
        logger.info("Database reset complete!")
        await engine.dispose()
        return True
    except Exception as e:
        logger.error("Failed to reset database", error=str(e))
        raise


if __name__ == "__main__":
    asyncio.run(reset_database())

