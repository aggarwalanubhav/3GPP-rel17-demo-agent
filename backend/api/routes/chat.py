from fastapi import APIRouter, HTTPException, File, UploadFile, Form
from fastapi.responses import StreamingResponse
from typing import List, Dict
import asyncio
import json
import sys
import os

# Add path to your existing modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.agent_core.query_manager import async_handle_user_query_with_streaming
from app.nlp.context_memory import enhanced_memory

router = APIRouter()

# In-memory per-session log store (consider TTL or persistent store later)
session_logs: Dict[str, str] = {}

@router.post("/stream")
async def stream_chat(
    message: str = Form(default=""),
    mode: str = Form(default="basic"),
    files: List[UploadFile] = File(default=[]),
    session_id: str = Form(default=""),
    include_logs: bool = Form(default=True),
):
    """
    Stream chat responses with proper file upload support.
    Also supports session-based re-use of previously uploaded logs via `session_id`.
    """

    # Pre-read uploaded files within request scope to avoid closed-file I/O during streaming
    log_content = None
    if files and len(files) > 0:
        valid_files = [f for f in files if f.filename and f.filename.strip()]
        if valid_files:
            file_contents = []
            for file in valid_files:
                try:
                    content_bytes = await file.read()
                    try:
                        text_content = content_bytes.decode('utf-8')
                    except UnicodeDecodeError:
                        try:
                            text_content = content_bytes.decode('latin1')
                        except UnicodeDecodeError:
                            text_content = content_bytes.decode('utf-8', errors='replace')

                    file_header = f"\n{'='*60}\n📁 FILE: {file.filename} ({len(content_bytes)} bytes)\n{'='*60}\n"
                    file_contents.append(file_header + text_content)
                except Exception as e:
                    error_msg = f"\n❌ ERROR reading {file.filename}: {str(e)}\n"
                    file_contents.append(error_msg)
            if file_contents:
                log_content = "\n".join(file_contents)

    # Persist uploaded logs against the session_id (overwrites previous for simplicity)
    if log_content and session_id:
        session_logs[session_id] = log_content

    # If no new files, use previously stored session logs (if allowed)
    if not log_content and include_logs and session_id and session_id in session_logs:
        log_content = session_logs[session_id]

    # Decide final query before starting the stream
    if message and message.strip():
        final_query = f"{message.strip()}\n\nLog Content:\n{log_content}" if log_content else message.strip()
    elif log_content:
        final_query = f"""Please analyze the following log files using your intelligence:

1. Explain what is happening in the logs
2. Highlight the flow and sequence of events
3. Identify any issues, errors, or anomalies present
4. Provide insights on performance and protocol behavior
5. Suggest any optimizations or debugging steps if needed

Log Content:
{log_content}"""
    else:
        final_query = "Hello! Please upload log files for analysis or ask a question about 3GPP Rel17."

    async def generate_response():
        try:
            # Classify progress-style lines so the UI can treat them as transient status
            def is_progress(text: str) -> bool:
                if not text:
                    return False
                t = text.strip().lower()
                return (
                    t.startswith('🔍') or
                    t.startswith('🧠') or
                    'found cached results' in t or
                    t.startswith('searching') or
                    t.startswith('generating')
                )

            # Stream response to agents using precomputed inputs
            async for partial_response in async_handle_user_query_with_streaming(final_query, log_content):
                chunk = {
                    "type": "status" if is_progress(partial_response) else "content",
                    "content": partial_response,
                    "timestamp": str(asyncio.get_event_loop().time())
                }
                yield f"data: {json.dumps(chunk)}\n\n"

            completion_chunk = {
                "type": "complete",
                "suggestions": enhanced_memory.get_personalized_suggestions()[:3]
            }
            yield f"data: {json.dumps(completion_chunk)}\n\n"

        except Exception as e:
            error_chunk = {
                "type": "error",
                "content": f"Server error: {str(e)}"
            }
            yield f"data: {json.dumps(error_chunk)}\n\n"

    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )