import { useState } from 'react';
import { Edit2, Save, X } from 'lucide-react';
import { apiService } from '../services/api';

interface WarTitleEditorProps {
  scanId: string;
  currentWarTitle?: string;
  onUpdate?: (warTitle: string) => void;
}

export default function WarTitleEditor({ scanId, currentWarTitle, onUpdate }: WarTitleEditorProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [warTitle, setWarTitle] = useState(currentWarTitle || '');
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSave = async () => {
    if (!warTitle.trim()) {
      setError('War title cannot be empty');
      return;
    }

    setIsSaving(true);
    setError(null);

    try {
      await apiService.updateWarTitle(scanId, warTitle.trim());
      setIsEditing(false);
      if (onUpdate) {
        onUpdate(warTitle.trim());
      }
    } catch (err) {
      setError('Failed to update war title');
      console.error('Error updating war title:', err);
    } finally {
      setIsSaving(false);
    }
  };

  const handleCancel = () => {
    setWarTitle(currentWarTitle || '');
    setIsEditing(false);
    setError(null);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSave();
    } else if (e.key === 'Escape') {
      handleCancel();
    }
  };

  if (!isEditing && !currentWarTitle) {
    return (
      <button
        onClick={() => setIsEditing(true)}
        className="btn btn-sm btn-outline btn-primary gap-2"
      >
        <Edit2 className="w-4 h-4" />
        Set War Title
      </button>
    );
  }

  if (!isEditing) {
    return (
      <div className="flex items-center gap-2">
        <div className="badge badge-primary badge-lg gap-2">
          {currentWarTitle}
        </div>
        <button
          onClick={() => setIsEditing(true)}
          className="btn btn-ghost btn-xs btn-circle"
          title="Edit war title"
        >
          <Edit2 className="w-3 h-3" />
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-2">
        <input
          type="text"
          value={warTitle}
          onChange={(e) => setWarTitle(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="e.g., Pass 4 war (zone 5)"
          className="input input-bordered input-sm flex-1"
          autoFocus
          disabled={isSaving}
        />
        <button
          onClick={handleSave}
          disabled={isSaving || !warTitle.trim()}
          className="btn btn-sm btn-primary gap-2"
        >
          <Save className="w-4 h-4" />
          {isSaving ? 'Saving...' : 'Save'}
        </button>
        <button
          onClick={handleCancel}
          disabled={isSaving}
          className="btn btn-sm btn-ghost gap-2"
        >
          <X className="w-4 h-4" />
          Cancel
        </button>
      </div>
      {error && (
        <div className="alert alert-error alert-sm">
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}
