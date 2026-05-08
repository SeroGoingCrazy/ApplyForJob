"use client";

import { useState, useRef, useEffect } from "react";
import { Draggable } from "@hello-pangea/dnd";
import type { Application } from "@/lib/types";

interface KanbanCardProps {
  application: Application;
  index: number;
  onNotesUpdate: (jobId: string, notes: string) => void;
}

export default function KanbanCard({
  application: app,
  index,
  onNotesUpdate,
}: KanbanCardProps) {
  const [editingNotes, setEditingNotes] = useState(false);
  const [notes, setNotes] = useState(app.notes || "");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (editingNotes && textareaRef.current) {
      textareaRef.current.focus();
    }
  }, [editingNotes]);

  const saveNotes = () => {
    setEditingNotes(false);
    if (notes !== (app.notes || "")) {
      onNotesUpdate(app.job_id, notes);
    }
  };

  return (
    <Draggable draggableId={app.job_id} index={index}>
      {(provided, snapshot) => (
        <div
          ref={provided.innerRef}
          {...provided.draggableProps}
          {...provided.dragHandleProps}
          className={`rounded-lg border bg-white p-3 mb-2 shadow-sm transition-shadow ${
            snapshot.isDragging ? "shadow-md ring-2 ring-blue-300" : ""
          }`}
          style={provided.draggableProps.style}
        >
          <p className="font-medium text-sm text-gray-900 leading-snug">
            {app.job_title}
          </p>
          <p className="text-xs text-gray-500 mt-0.5">{app.company}</p>

          <div className="flex items-center gap-2 mt-2 text-xs text-gray-400">
            <span>{app.method}</span>
            <span>&middot;</span>
            <span>{new Date(app.applied_at).toLocaleDateString()}</span>
          </div>

          {app.url && (
            <a
              href={app.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-blue-500 hover:underline mt-1 inline-block"
            >
              View posting
            </a>
          )}

          <div className="mt-2 border-t pt-2">
            {editingNotes ? (
              <textarea
                ref={textareaRef}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                onBlur={saveNotes}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    saveNotes();
                  }
                }}
                className="w-full text-xs text-gray-600 border border-gray-200 rounded px-2 py-1 resize-none focus:outline-none focus:ring-1 focus:ring-blue-400"
                rows={2}
                placeholder="Add notes..."
              />
            ) : (
              <p
                onClick={() => setEditingNotes(true)}
                className="text-xs text-gray-400 cursor-pointer hover:text-gray-600 min-h-[1.25rem]"
              >
                {app.notes || "Click to add notes..."}
              </p>
            )}
          </div>
        </div>
      )}
    </Draggable>
  );
}
