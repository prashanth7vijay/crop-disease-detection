from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

FIRESTORE_COLLECTION_PREDICTIONS = "prediction_history"
FIRESTORE_COLLECTION_USERS = "users"


@dataclass
class Prediction:

    prediction_id: str
    uid: str
    user_email: Optional[str]
    image_url: str
    image_storage_path: str
    disease_name: str
    crop_type: str
    confidence: float
    top_predictions: List[Dict[str, Any]] = field(default_factory=list)
    model_version: str = "unknown"
    processing_time_ms: float = 0.0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_firestore_dict(self) -> Dict[str, Any]:
        
        return {
            "predictionId": self.prediction_id,
            "uid": self.uid,
            "userEmail": self.user_email,
            "imageUrl": self.image_url,
            "imageStoragePath": self.image_storage_path,
            "diseaseName": self.disease_name,
            "cropType": self.crop_type,
            "confidence": self.confidence,
            "topPredictions": self.top_predictions,
            "modelVersion": self.model_version,
            "processingTimeMs": self.processing_time_ms,
            "createdAt": self.created_at,
        }

    @classmethod
    def from_firestore_dict(cls, data: Dict[str, Any]) -> "Prediction":
        
        return cls(
            prediction_id=data.get("predictionId") or data.get("_id", ""),
            uid=data.get("uid", ""),
            user_email=data.get("userEmail"),
            image_url=data.get("imageUrl", ""),
            image_storage_path=data.get("imageStoragePath", ""),
            disease_name=data.get("diseaseName", "Unknown"),
            crop_type=data.get("cropType", "Unknown"),
            confidence=float(data.get("confidence", 0.0)),
            top_predictions=data.get("topPredictions", []),
            model_version=data.get("modelVersion", "unknown"),
            processing_time_ms=float(data.get("processingTimeMs", 0.0)),
            created_at=data.get("createdAt", datetime.now(timezone.utc)),
        )

    def to_api_response_dict(self) -> Dict[str, Any]:
        
        from utils.timestamp_utils import firestore_timestamp_to_iso

        return {
            "predictionId": self.prediction_id,
            "imageUrl": self.image_url,
            "diseaseName": self.disease_name,
            "cropType": self.crop_type,
            "confidence": self.confidence,
            "topPredictions": self.top_predictions,
            "modelVersion": self.model_version,
            "processingTimeMs": self.processing_time_ms,
            "createdAt": firestore_timestamp_to_iso(self.created_at) or str(self.created_at),
        }