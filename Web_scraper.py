from  bs4 import BeautifulSoup
import requests
from fake_useragent import UserAgent
import os
import re
from Database import DataInsert
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | Line:%(lineno)d | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
        logging.FileHandler("web_scraper.log", mode='a', encoding='utf-8'),]
)
logger = logging.getLogger(__name__)
class WebScraper:
    def __init__(self,url):
        self.url = url
        self.response = None
        logger.info(f"Webscraper intilized for URL: {self.url}")
    def request(self):
        ua = UserAgent()
        proxies = {
            'http' : 'ce42509537a8eed9520a__cr.in:25ea7a1cfec42236@gw.dataimpulse.com:823',
            'https':'ce42509537a8eed9520a__cr.in:25ea7a1cfec42236@gw.dataimpulse.com:823'
        }
        headers = {
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.flipkart.com/',
            'Host': 'www.flipkart.com',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
        }
        try:
            logger.info(f"Sending request to :{self.url}")
            response = requests.get(self.url,headers=headers,proxies=proxies,timeout=5)
            self.response = response
            logger.info(f"Response recived succsfully  [Status:{response.status_code}]")
            soup = BeautifulSoup(response.text, 'html.parser')
            return soup
        except Exception as e:
            logger.exception(f"Result failed:{e}")
    def page_retrivel(self,soup):
        try:
            file_name = 'soup.html'
            if '.html' in file_name:
                with open(file_name,'w',encoding='utf-8') as f:
                    f.write(soup.prettify())
                logger.info(f"Html file is safed successfully as {os.path.abspath(file_name)}")
            else:
                logger.warning("Invalid file name skiping save step")
        except Exception as e:
            logger.exception("Erorr while saving the file")

class DataCollaction:
    def __init__(self,soup):
        self.soup = soup
    def Product_collection(self):
        classes = ['yKfJKb row','cPHDOP', 'tUxRFH']
        products = None
        
        # Step 1: Find Product Containers
        for cls in classes:
            product_divs = self.soup.find_all('div', class_=cls)
            if product_divs:
                products = product_divs
                logger.info("got data from class %s (count=%d)", cls, len(products))
                break
        
        if not products:
            # Try new structure with style attribute
            product_divs = self.soup.find_all('div', style=lambda value: value and 'min-height:154px' in value)
            if product_divs:
                products = product_divs
                logger.info("got data from new structure (count=%d)", len(products))
            else:
                logger.debug("no data found for any class")
                return []

        product_data = []
        for item in products:
            name = None
            brand = None
            current_price = None
            original_price = None
            rating = None
            rating_count = None
            review = None
            discount = None
            image = None
            link = None

            # Check for Old Structure Indicators
            if item.select_one("div.KzDlHZ"):
                # ----- Old Logic -----
                name_tag = item.select_one("div.KzDlHZ")
                name = name_tag.text.strip() if name_tag else None
                brand = name.split()[0] if name else None

                current_price_tag = item.select_one("div.Nx9bqj._4b5DiR")
                current_price = self.integer_varification(current_price_tag.text.strip()) if current_price_tag else None

                rating_tag = item.select_one("div.XQDdHH")  
                rating = self.float_varificaiotn(rating_tag.text.strip()) if rating_tag else None

                review_block = item.select_one("span.Wphh3N")
                review = self.review_count(review_block.get_text(strip=True)) if review_block else None
                rating_count = self.rating_count(review_block.get_text(strip=True)) if review_block else None
                
                discount_tag = item.select_one("div.UkUFwK span")
                discount = self.integer_varification(discount_tag.text.strip()) if discount_tag else None
                
                image_tag = item.select_one("img.DByuf4")
                image = image_tag["src"] if image_tag else None
                
                if discount and current_price:
                    original_price = current_price + (current_price * discount / 100)
                
                link_tag = item.select_one("a.CGtC98")
                link = "https://www.flipkart.com" + link_tag["href"] if link_tag else None

            elif item.select_one("div.r-8akbws"):
                # ----- New Logic -----
                name_tag = item.select_one("div.r-8akbws")
                name = name_tag.text.strip() if name_tag else None
                brand = name.split()[0] if name else None

                link_tag = item.select_one("a")
                link = "https://www.flipkart.com" + link_tag["href"] if link_tag else None

                # Prices & Discount
                price_divs = item.select("div.r-11wrixw")
                for div in price_divs:
                    text = div.text.strip()
                    style = div.get('style', '')
                    if '%' in text:
                        discount = self.integer_varification(text)
                    elif '₹' in text:
                        if 'line-through' in style:
                            original_price = self.integer_varification(text)
                        else:
                            current_price = self.integer_varification(text)

                image_tag = item.select_one("img")
                image = image_tag["src"] if image_tag else None

                rating_count_tag = item.select_one("div.r-1kihuf0")
                rating_count = self.rating_count(rating_count_tag.text.strip()) if rating_count_tag else None
            
            else:
                # Unknown structure within the container
                logger.warning("Unknown item structure, skipping")
                continue

            if name:
                product_data.append((
                    name, brand, current_price, original_price, rating, rating_count,
                    review, discount, image, link
                ))
            else:
                logger.warning(f"Skipping product because name is empty or None. Name tag found: {bool(item.select_one('div.KzDlHZ') or item.select_one('div.r-8akbws'))}")
        
        return product_data

    def integer_varification(self,value):
        try:
            logger.info(f"Tring to covert vlaue {value} to interger")
            value = re.sub(r'[^0-9.]','',value)
            value=int(value)
            return value
        except Exception as e:
            logger.error(f"Incounterd error {e}")
    def float_varificaiotn(self,value):
        try:
            logger.info(f"Tring to covert vlaue {value} to float")
            value = re.sub(r'[^0-9.]','',value)
            value = float(value)
            return value
        except Exception as e:
            logger.error(f"Incounterd error {e}")

    def String_varification(self,value):
        try:
            if value is not None and str(value).strip()!="":
                return str(value).strip()
            else:
                return None
        except Exception :
            return None
    def rating_count(self,value):
        try:
            logger.info(f"Tring to covert vlaue {value} to interger")
            value=value.split(" ")[0]
            value= value.replace(',','')
            value = re.sub(r'[^0-9.]','',value)
            value = int(value)
            logger.info("value is coverted to int sussfully")
            return value
        except Exception as e:
            logger.error("Got error can't cover the valeu to int ",e)
            return None
    def review_count(self,value):
        try:
            logger.info(f"Tring to covert vlaue {value} to interger")
            value=value.split("&")
            value = value[1]
            value=value.split(" ")[0]
            value = re.sub(r'[^0-9.]','',value)
            value = int(value)
            return value
        except Exception as e:
            logger.error("Got error can't cover the valeu to int ",e)
            return None

class ProductHandler:
      def __init__(self,table_name):
          self.table_name = table_name
      def data_send(self, name, brand, current_price, original_price, rating , rating_count, review_block, discount, image, link):
        try:
            db = DataInsert(self.table_name)
            db.data_insert(name, brand, current_price, original_price, rating, rating_count,review_block, discount, image, link)
            db.close()
            logger.info(f"Inserted: {name} | {brand} | {current_price}")
        except Exception as e:
            logger.error(f"Error inserting data for {name}: {e}")
        except Exception as e:
            logger.exception(f"Error inserting data for {name}: {e}")



def main():   
    page_number = 1
    url = f'https://www.flipkart.com/computers/monitors/pr?sid=6bo%2C9no&fm=neo%2Fmerchandising&iid=M_ce1a6f68-d7d2-4ae1-875c-0d0877d9a11f_2_372UD5BXDFYS_MC.ECL5SFI77NSY&otracker1=hp_rich_navigation_PINNED_neo%2Fmerchandising_NA_NAV_EXPANDABLE_navigationCard_cc_3_L2_view-all&cid=ECL5SFI77NSY&p%5B%5D=facets.fulfilled_by%255B%255D%3DFlipkart%2BAssured&p%5B%5D=facets.brand%255B%255D%3Dacer&ctx=eyJjYXJkQ29udGV4dCI6eyJhdHRyaWJ1dGVzIjp7InZhbHVlQ2FsbG91dCI6eyJtdWx0aVZhbHVlZEF0dHJpYnV0ZSI6eyJrZXkiOiJ2YWx1ZUNhbGxvdXQiLCJpbmZlcmVuY2VUeXBlIjoiVkFMVUVfQ0FMTE9VVCIsInZhbHVlcyI6WyJGcm9tIOKCuTY1OTkiXSwidmFsdWVUeXBlIjoiTVVMVElfVkFMVUVEIn19LCJ0aXRsZSI6eyJtdWx0aVZhbHVlZEF0dHJpYnV0ZSI6eyJrZXkiOiJ0aXRsZSIsImluZmVyZW5jZVR5cGUiOiJUSVRMRSIsInZhbHVlcyI6WyJNb25pdG9ycyJdLCJ2YWx1ZVR5cGUiOiJNVUxUSV9WQUxVRUQifX0sImhlcm9QaWQiOnsic2luZ2xlVmFsdWVBdHRyaWJ1dGUiOnsia2V5IjoiaGVyb1BpZCIsImluZmVyZW5jZVR5cGUiOiJQSUQiLCJ2YWx1ZSI6Ik1PTkdURkEzSlVZRUhISFciLCJ2YWx1ZVR5cGUiOiJTSU5HTEVfVkFMVUVEIn19fX19&page={page_number}'
    web_scraper = WebScraper(url)
    soup = web_scraper.request()
    try:
        web_scraper.page_retrivel(soup)
    except Exception as e:
        logger.error(f"Got error in saving the file {e}")
    if soup:
        data_collection = DataCollaction(soup)
        logger.info("Data Collection intilized")
        all_products = data_collection.Product_collection()
        if all_products:
            logger.info("Got all products")
        else:
            logger.debug("Not got all product")
        handler = ProductHandler('flip_kart_data')
        logger.info("handler intilized")
        for product in all_products:
            handler.data_send(*product)
            logger.info(f"Inserted product: {product[0]} | Brand: {product[1]} | Price: {product[2]}")
    else:
        logger.error("No soup object returned — scraping failed.")


if __name__ == '__main__':
    main()