import os
import glob
import logging
from dotenv import load_dotenv
load_dotenv(override=True)

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import AzureSearch


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
                    )

logger = logging.getLogger("indexer")

def index_docs():
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_folder = os.path.join(current_dir, "../../backend/data")
    
    logger.info("="*60)
    logger.info("Environment configuration check")
    logger.info(f"AZURE_OPENAI_ENDPOINT: {os.getenv('AZURE_OPENAI_ENDPOINT')}")
    logger.info(f"AZURE_OPENAI_API_VERSION: {os.getenv('AZURE_OPENAI_API_VERSION')}")
    logger.info(f"Embedding Deployment: {os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT','text-embedding-3-small')}")
    logger.info(f"AZURE_SEARCH_ENDPOINT: {os.getenv('AZURE_SEARCH_ENDPOINT')}")
    logger.info(f"AZURE_SEARCH_INDEX_NAME: {os.getenv('AZURE_SEARCH_INDEX_NAME')}")
    logger.info("="*60)
    
    
    required_vars = [
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_VERSION",
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT",
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_SEARCH_INDEX_NAME"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        logger.error("Please set the missing environment variables and try again.")
        return
    
    try:
        logger.info("Initializing Azure OpenAI Embeddings....")
        embeddings = AzureOpenAIEmbeddings(
            azure_deployment = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT','text-embedding-3-small'),
            azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT'),
            api_key=os.getenv('AZURE_OPENAI_API_KEY'),
            openia_api_version = os.getenv('AZURE_OPENAI_API_VERSION')               
            )
        logger.info("Embeddings model initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize Azure OpenAI Embeddings: {e}")
        logger.error("Please check your Azure OpenAI configuration and try again.")
        return
    
        
    try:
        logger.info("Initializing Azure AI Search Vector Store....")
        index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")
        vector_store = AzureSearch(
            azure_search_endpoint = os.getenv('AZURE_SEARCH_ENDPOINT'),
            azure_search_key = os.getenv('AZURE_SEARCH_KEY'),
            index_name= index_name,
            embedding_function = embeddings.embed_query         
            )
        logger.info(f"Vector store initialized successfully for index: {index_name}")
    except Exception as e:
        logger.error(f"Failed to initialize Azure OpenAI Embeddings: {e}")
        logger.error("Please check your Azure OpenAI configuration and try again.")
        return
    
    
    pdf_files = glob.glob(os.path.join(data_folder, "*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDF files found in {data_folder}. Please add PDF documents to index.")
    logger.info(f"Found {len(pdf_files)} PDF files to index.")
    
    all_splits = []
    
    for pdf_file in pdf_files:
        try:
            logger.info(f"Processing file: {pdf_file}")
            loader = PyPDFLoader(pdf_file)
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} pages from {pdf_file}")
            
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            chunks = text_splitter.split_documents(documents)
            logger.info(f"Split into {len(chunks)} chunks.")
            
            for chunk in chunks:
                chunk.metadata["source"] = os.path.basename(pdf_file)
                
            all_splits.extend(chunk)
            logger.info(f"Appended chunks from {pdf_file}. Total chunks so far: {len(all_splits)}")
            
        except Exception as e:
            logger.error(f"Error processing {pdf_file}: {e}")
            
    if all_splits:
        logger.info(f"Uploading {len(all_splits)} chunks to Azure Search index: {index_name}")
        try:
            vector_store.add_documents(documents=all_splits)
        except Exception as e:
            logger.error(f"Failed to upload documents: {e}")
    
    else:
        logger.warning("No document chunks to upload. Please check the PDF files and try again.")

if __name__ == "__main__":
    index_docs()