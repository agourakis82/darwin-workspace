#!/bin/bash
# Restore ChromaDB from backup

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <backup-file>"
    echo ""
    echo "Available backups:"
    kubectl exec -n darwin deployment/chromadb -- ls -lh /backup
    exit 1
fi

BACKUP_FILE="$1"

echo "🔄 Restoring ChromaDB from backup: $BACKUP_FILE"
echo ""

# Confirm
read -p "This will OVERWRITE current ChromaDB data. Continue? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "Aborted."
    exit 1
fi

# Stop ChromaDB temporarily
echo "⏸️ Scaling down ChromaDB..."
kubectl scale -n darwin deployment/chromadb --replicas=0
kubectl wait --for=delete pod -l app=chromadb -n darwin --timeout=60s

# Restore backup
echo "📦 Restoring data..."
kubectl exec -n darwin $(kubectl get pod -n darwin -l app=chromadb-backup -o name | head -1) -- \
    tar xzf /backup/$BACKUP_FILE -C /data

# Start ChromaDB
echo "▶️ Scaling up ChromaDB..."
kubectl scale -n darwin deployment/chromadb --replicas=1
kubectl wait --for=condition=ready pod -l app=chromadb -n darwin --timeout=120s

echo ""
echo "✅ Backup restored successfully!"
echo "Verify with: kubectl logs -n darwin deployment/chromadb"

