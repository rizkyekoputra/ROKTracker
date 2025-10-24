"""
Database Sync Script for RokTracker
Syncs local historical_data.db to Railway or other cloud storage

This allows:
- Run main.py locally to generate scanner data
- Push database to Railway so web dashboard can read it
- Pull updates from Railway if needed
"""

import sqlite3
import gzip
import json
import os
import requests
from pathlib import Path
from datetime import datetime
import argparse
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class DatabaseSync:
    def __init__(self, local_db_path: str = "historical_data.db"):
        self.local_db_path = Path(local_db_path)
        self.backup_path = self.local_db_path.parent / f"{self.local_db_path.stem}_backup.db"

    def create_backup(self) -> Path:
        """Create a backup of the local database before syncing"""
        if self.local_db_path.exists():
            import shutil
            shutil.copy2(self.local_db_path, self.backup_path)
            logger.info(f"Database backup created: {self.backup_path}")
            return self.backup_path
        return None

    def compress_database(self) -> Path:
        """Compress the database for transfer"""
        if not self.local_db_path.exists():
            logger.error(f"Database not found: {self.local_db_path}")
            return None

        compressed_path = self.local_db_path.parent / f"{self.local_db_path.stem}.db.gz"

        try:
            with open(self.local_db_path, 'rb') as f_in:
                with gzip.open(compressed_path, 'wb') as f_out:
                    f_out.writelines(f_in)

            original_size = self.local_db_path.stat().st_size
            compressed_size = compressed_path.stat().st_size
            compression_ratio = (1 - compressed_size / original_size) * 100

            logger.info(f"Database compressed: {compressed_path}")
            logger.info(f"Original: {original_size / 1024 / 1024:.2f}MB → Compressed: {compressed_size / 1024 / 1024:.2f}MB ({compression_ratio:.1f}% reduction)")

            return compressed_path
        except Exception as e:
            logger.error(f"Failed to compress database: {e}")
            return None

    def decompress_database(self, compressed_path: Path, output_path: Path) -> bool:
        """Decompress a database file"""
        try:
            with gzip.open(compressed_path, 'rb') as f_in:
                with open(output_path, 'wb') as f_out:
                    f_out.writelines(f_in)

            logger.info(f"Database decompressed: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to decompress database: {e}")
            return False

    def upload_to_endpoint(self, endpoint_url: str, api_key: str = None) -> bool:
        """Upload compressed database to a custom endpoint"""
        compressed = self.compress_database()
        if not compressed:
            return False

        try:
            headers = {}
            if api_key:
                headers['Authorization'] = f'Bearer {api_key}'

            with open(compressed, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    endpoint_url,
                    files=files,
                    headers=headers,
                    timeout=300  # 5 minute timeout
                )

            if response.status_code == 200:
                logger.info(f"Database uploaded successfully to {endpoint_url}")
                return True
            else:
                logger.error(f"Upload failed: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Failed to upload database: {e}")
            return False

    def download_from_endpoint(self, endpoint_url: str, api_key: str = None) -> bool:
        """Download compressed database from a custom endpoint"""
        try:
            headers = {}
            if api_key:
                headers['Authorization'] = f'Bearer {api_key}'

            response = requests.get(
                endpoint_url,
                headers=headers,
                timeout=300  # 5 minute timeout
            )

            if response.status_code == 200:
                temp_compressed = self.local_db_path.parent / "temp_download.db.gz"

                with open(temp_compressed, 'wb') as f:
                    f.write(response.content)

                self.create_backup()

                if self.decompress_database(temp_compressed, self.local_db_path):
                    temp_compressed.unlink()
                    logger.info(f"Database downloaded and extracted from {endpoint_url}")
                    return True
            else:
                logger.error(f"Download failed: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Failed to download database: {e}")
            return False

    def get_database_info(self) -> dict:
        """Get information about the local database"""
        if not self.local_db_path.exists():
            return {"status": "not_found"}

        try:
            conn = sqlite3.connect(self.local_db_path)
            cursor = conn.cursor()

            # Get table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]

            # Get row counts for each table
            table_stats = {}
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                table_stats[table] = cursor.fetchone()[0]

            # Get latest scan info
            cursor.execute("""
                SELECT scan_id, scan_date, scan_name
                FROM scans
                ORDER BY scan_date DESC
                LIMIT 1
            """)
            latest_scan = cursor.fetchone()

            conn.close()

            return {
                "status": "ok",
                "file_path": str(self.local_db_path),
                "file_size_mb": self.local_db_path.stat().st_size / 1024 / 1024,
                "last_modified": datetime.fromtimestamp(self.local_db_path.stat().st_mtime).isoformat(),
                "tables": tables,
                "row_counts": table_stats,
                "latest_scan": {
                    "scan_id": latest_scan[0],
                    "scan_date": latest_scan[1],
                    "scan_name": latest_scan[2]
                } if latest_scan else None
            }
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {"status": "error", "message": str(e)}


def main():
    parser = argparse.ArgumentParser(
        description="Sync RokTracker database with cloud storage"
    )
    parser.add_argument(
        "--action",
        choices=["info", "backup", "compress", "upload", "download"],
        required=True,
        help="Action to perform"
    )
    parser.add_argument(
        "--endpoint",
        help="API endpoint URL for upload/download"
    )
    parser.add_argument(
        "--api-key",
        help="API key for authentication"
    )
    parser.add_argument(
        "--db-path",
        default="historical_data.db",
        help="Path to local database (default: historical_data.db)"
    )

    args = parser.parse_args()

    sync = DatabaseSync(args.db_path)

    if args.action == "info":
        info = sync.get_database_info()
        print("\n=== Database Information ===")
        print(json.dumps(info, indent=2))

    elif args.action == "backup":
        sync.create_backup()

    elif args.action == "compress":
        sync.compress_database()

    elif args.action == "upload":
        if not args.endpoint:
            logger.error("--endpoint required for upload action")
            return
        sync.upload_to_endpoint(args.endpoint, args.api_key)

    elif args.action == "download":
        if not args.endpoint:
            logger.error("--endpoint required for download action")
            return
        sync.download_from_endpoint(args.endpoint, args.api_key)


if __name__ == "__main__":
    main()
