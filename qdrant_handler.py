import logging
import uuid
from typing import List, Optional, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from langchain_ollama.embeddings import OllamaEmbeddings
import config

logger = logging.getLogger(__name__)


class QdrantHandler:
    """Handle Qdrant vector database operations."""

    def __init__(self):
        """Initialize Qdrant client and embeddings model."""
        try:
            self.client = QdrantClient(
                url=config.QDRANT_URL,
                api_key=config.QDRANT_API_KEY,
            )
            
            self.embeddings = OllamaEmbeddings(
                model=config.OLLAMA_EMBEDDING_MODEL,
                base_url=config.OLLAMA_BASE_URL,
            )
            
            self.collection_name = config.QDRANT_COLLECTION_NAME
            self.vector_size = 1024  # Size of mxbai-embed-large embeddings
            
            self._initialize_collection()
            logger.info("Qdrant handler initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Qdrant handler: {str(e)}")
            raise

    def _initialize_collection(self) -> None:
        """Initialize collection if it doesn't exist."""
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]
            
            if self.collection_name not in collection_names:
                logger.info(f"Creating collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE,
                    ),
                )
                logger.info(f"Collection {self.collection_name} created successfully")
            else:
                logger.info(f"Collection {self.collection_name} already exists")
                
        except Exception as e:
            logger.error(f"Error initializing collection: {str(e)}")
            raise

    def add_documents(
        self,
        texts: List[str],
        metadata: Dict[str, Any] = None,
    ) -> List[str]:
        """
        Add documents to Qdrant.

        Args:
            texts: List of text chunks
            metadata: Metadata associated with documents

        Returns:
            List of document IDs
        """
        try:
            if not texts:
                logger.warning("No texts provided to add to Qdrant")
                return []

            # Generate embeddings
            logger.info(f"Generating embeddings for {len(texts)} text chunks")
            embeddings = self.embeddings.embed_documents(texts)
            
            # Create points
            points = []
            doc_ids = []
            
            for i, (text, embedding) in enumerate(zip(texts, embeddings)):
                point_id = str(uuid.uuid4())
                doc_ids.append(point_id)
                
                payload = {"text": text}
                if metadata:
                    payload.update(metadata)
                
                point = PointStruct(
                    id=hash(point_id) % (2**63),  # Convert UUID to positive integer
                    vector=embedding,
                    payload=payload,
                )
                points.append(point)
            
            # Upload to Qdrant
            logger.info(f"Uploading {len(points)} points to Qdrant")
            self.client.upsert(
                collection_name=self.collection_name,
                points=points,
            )
            
            logger.info(f"Successfully added {len(doc_ids)} documents to Qdrant")
            return doc_ids
            
        except Exception as e:
            logger.error(f"Error adding documents to Qdrant: {str(e)}")
            raise

    def search_documents(
        self,
        query: str,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.

        Args:
            query: Search query
            top_k: Number of top results to return

        Returns:
            List of similar documents with scores
        """
        try:
            import requests
            
            logger.info(f"Searching for: {query}")
            
            if not query.strip():
                logger.warning("Empty query")
                return []
            
            # Generate embedding for query
            query_embedding = self.embeddings.embed_query(query)
            
            # Use Qdrant REST API directly for search
            url = f"{config.QDRANT_URL}/collections/{self.collection_name}/points/search"
            
            search_payload = {
                "vector": query_embedding,
                "limit": top_k,
                "with_payload": True,
                "with_vectors": False,
            }
            
            response = requests.post(url, json=search_payload)
            response.raise_for_status()
            
            search_result = response.json()
            
            # Format results
            results = []
            if "result" in search_result:
                for scored_point in search_result["result"]:
                    try:
                        result = {
                            "id": str(scored_point.get("id", "")),
                            "score": float(scored_point.get("score", 0)),
                            "text": str(scored_point.get("payload", {}).get("text", "")),
                            "metadata": {
                                k: v for k, v in scored_point.get("payload", {}).items()
                                if k != "text"
                            },
                        }
                        results.append(result)
                    except Exception as e:
                        logger.warning(f"Error processing search result: {str(e)}")
                        continue
            
            logger.info(f"Found {len(results)} similar documents")
            return results
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []

    def get_collection_info(self) -> Dict[str, Any]:
        """Get collection statistics."""
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                "name": self.collection_name,
                "points_count": collection_info.points_count,
                "status": str(collection_info.status) if hasattr(collection_info, 'status') else "unknown",
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            raise

    def delete_collection(self) -> bool:
        """Delete the entire collection."""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Collection {self.collection_name} deleted")
            return True
        except Exception as e:
            logger.error(f"Error deleting collection: {str(e)}")
            return False
