import mysql.connector
import logging
import os
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | Line:%(lineno)d | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
    logging.FileHandler("data_base.log", mode='a', encoding='utf-8'),]
    )
logger = logging.getLogger(__name__)

class SqlLogger:
        def __init__(self):
            try:
                self.connection = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="Deepakpant@001",
                    database="web_scraper"
                )
                self.cursor = self.connection.cursor()
                logger.info("Connected to database successfully.")
            except mysql.connector.Error as err:
                logger.exception(f"MySQL connection error: {err}")


class DataInsert(SqlLogger):
    def __init__(self, table_name):
        super().__init__()
        self.table_name = table_name
        logger.info(f"Initialized DataInsert for table '{table_name}'")

        # ✅ Create table safely
        try:
            create_table = f"""
            CREATE TABLE IF NOT EXISTS {self.table_name} (
                id INT AUTO_INCREMENT PRIMARY KEY,
                product_name VARCHAR(255),
                brand VARCHAR(100),
                price INT,
                original_price INT,
                rating FLOAT,
                rating_count INT,
                review_count INT(50),
                discount INT,
                image_url TEXT,
                product_link TEXT
            );
            """
            self.cursor.execute(create_table)
            self.connection.commit()
            logger.info(f"Table '{self.table_name}' created successfully.")
        except Exception as e:
            logger.exception("Error creating table")
            self.connection.rollback()

    # ✅ Data insertion method
    def data_insert(self, name, brand, price, original_price, rating, rating_count,review_count, discount, image_url, product_link):
        try:
            insert_query = f"""
                INSERT INTO {self.table_name}
                (product_name, brand, price, original_price, rating,rating_count, review_count, discount, image_url, product_link)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(insert_query, (name, brand, price, original_price, rating, rating_count,review_count, discount, image_url, product_link))
            self.connection.commit()
            logger.info(f"✅ Inserted: {name} | {brand} | {price}")
        except Exception as e:
            logger.exception(f"❌ Error inserting data for '{name}': {e}")
            self.connection.rollback()

    def close(self):
        """Close database connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            logger.info("Database connection closed successfully.")
        except Exception as e:
            logger.exception(f"Error closing connection: {e}")

    def __del__(self):
        self.close()
class DataQueery(SqlLogger):
    def __init__(self,table_name):
        self.table_name =table_name
        super.__init__()
    
        

