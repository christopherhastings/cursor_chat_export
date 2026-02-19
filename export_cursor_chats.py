#!/usr/bin/env python3
"""
Export Cursor chat history to markdown files.

This script reads all chat transcripts from the Cursor projects directory
and converts them to clean markdown format with proper formatting for
code blocks, thinking sections, and tool calls.
"""

import os
import re
from pathlib import Path
from datetime import datetime
import json

# Configuration
CURSOR_PROJECTS_DIR = Path.home() / ".cursor" / "projects"
PROJECT_NAME = "Users-christopherhastings-Memoria-Memoria-Application-mama-memory-bank"
TRANSCRIPTS_DIR = CURSOR_PROJECTS_DIR / PROJECT_NAME / "agent-transcripts"
OUTPUT_DIR = Path.home() / "Memoria" / "Memoria Application" / "mama-memory-bank" / "cursor_chat_exports"


def clean_title(text):
    """Generate a clean filename from a title."""
    # Remove special characters and limit length
    cleaned = re.sub(r'[^\w\s-]', '', text)
    cleaned = re.sub(r'[-\s]+', '-', cleaned)
    return cleaned[:100].strip('-')


def extract_title_from_query(query):
    """Extract a title from the first user query."""
    # Remove <user_query> tags if present
    query = re.sub(r'<user_query>|</user_query>', '', query)
    
    # Take first line or first sentence
    lines = query.strip().split('\n')
    title = lines[0].strip()
    
    # If too long, truncate at first sentence
    if len(title) > 100:
        sentences = re.split(r'[.!?]+', title)
        if sentences:
            title = sentences[0]
    
    return title[:200]


def parse_transcript(content):
    """Parse a transcript file and extract structured conversation."""
    lines = content.split('\n')
    
    conversation = []
    current_speaker = None
    current_content = []
    in_thinking = False
    in_tool_call = False
    in_tool_result = False
    
    for line in lines:
        # Detect speaker changes
        if line.startswith('user:'):
            if current_speaker:
                conversation.append({
                    'speaker': current_speaker,
                    'content': '\n'.join(current_content)
                })
            current_speaker = 'user'
            current_content = []
        elif line.startswith('A:'):
            if current_speaker:
                conversation.append({
                    'speaker': current_speaker,
                    'content': '\n'.join(current_content)
                })
            current_speaker = 'assistant'
            current_content = []
        else:
            current_content.append(line)
    
    # Add final message
    if current_speaker:
        conversation.append({
            'speaker': current_speaker,
            'content': '\n'.join(current_content)
        })
    
    return conversation


def format_content_as_markdown(content):
    """Format content with proper markdown structure."""
    # Clean up the content
    result = []
    lines = content.split('\n')
    
    in_code_block = False
    in_thinking = False
    in_tool_section = False
    
    for line in lines:
        # Handle [Thinking] sections
        if '[Thinking]' in line:
            if in_thinking:
                result.append('')
            result.append('### 🤔 Thinking')
            result.append('')
            in_thinking = True
            # Get the content after [Thinking]
            thinking_content = line.split('[Thinking]', 1)[1].strip()
            if thinking_content:
                result.append(thinking_content)
            continue
        
        # Handle [Tool call] sections
        if '[Tool call]' in line or '[Tool result]' in line:
            if '[Tool call]' in line:
                result.append('')
                result.append('### 🔧 Tool Call')
                result.append('')
                result.append('```')
                in_tool_section = True
            elif '[Tool result]' in line:
                if in_tool_section:
                    result.append('```')
                    in_tool_section = False
                result.append('')
                result.append('### 📋 Tool Result')
                result.append('')
            continue
        
        # Handle code blocks that start with ```
        if line.strip().startswith('```'):
            if not in_code_block:
                in_code_block = True
                # If we were in a tool section, close it first
                if in_tool_section:
                    result.append('```')
                    result.append('')
                    in_tool_section = False
            else:
                in_code_block = False
            result.append(line)
            continue
        
        # Regular content
        if line.strip() or result:  # Skip leading empty lines
            result.append(line)
    
    # Close any open tool sections
    if in_tool_section:
        result.append('```')
    
    return '\n'.join(result)


def convert_transcript_to_markdown(transcript_path):
    """Convert a single transcript to markdown format."""
    with open(transcript_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    conversation = parse_transcript(content)
    
    # Extract title from first user message
    title = "Untitled Chat"
    if conversation and conversation[0]['speaker'] == 'user':
        first_query = conversation[0]['content']
        title = extract_title_from_query(first_query)
    
    # Get file modification time
    mod_time = datetime.fromtimestamp(transcript_path.stat().st_mtime)
    
    # Build markdown
    md_lines = [
        f"# {title}",
        "",
        f"**Date**: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Conversation ID**: `{transcript_path.stem}`",
        "",
        "---",
        ""
    ]
    
    # Add conversation
    for msg in conversation:
        if msg['speaker'] == 'user':
            md_lines.append("## 👤 User")
            md_lines.append("")
        else:
            md_lines.append("## 🤖 Assistant")
            md_lines.append("")
        
        formatted_content = format_content_as_markdown(msg['content'])
        md_lines.append(formatted_content)
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")
    
    return '\n'.join(md_lines), title


def export_all_transcripts():
    """Export all transcript files to markdown."""
    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Get all transcript files
    transcript_files = sorted(TRANSCRIPTS_DIR.glob('*.txt'), key=lambda p: p.stat().st_mtime, reverse=True)
    
    print(f"Found {len(transcript_files)} transcript files")
    print(f"Exporting to: {OUTPUT_DIR}")
    print()
    
    # Create an index file
    index_lines = [
        "# Cursor Chat History Export",
        "",
        f"**Export Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Total Conversations**: {len(transcript_files)}",
        "",
        "---",
        "",
        "## Conversations",
        ""
    ]
    
    exported_count = 0
    for transcript_file in transcript_files:
        try:
            # Convert to markdown
            markdown_content, title = convert_transcript_to_markdown(transcript_file)
            
            # Generate filename
            clean_filename = clean_title(title)
            if not clean_filename:
                clean_filename = transcript_file.stem
            
            # Add timestamp to avoid conflicts
            mod_time = datetime.fromtimestamp(transcript_file.stat().st_mtime)
            filename = f"{mod_time.strftime('%Y%m%d_%H%M%S')}_{clean_filename}.md"
            
            # Write markdown file
            output_path = OUTPUT_DIR / filename
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            # Add to index
            index_lines.append(f"- [{title}]({filename}) - {mod_time.strftime('%Y-%m-%d %H:%M')}")
            
            exported_count += 1
            print(f"✓ Exported: {title[:80]}")
            
        except Exception as e:
            print(f"✗ Error processing {transcript_file.name}: {e}")
    
    # Write index file
    index_path = OUTPUT_DIR / "INDEX.md"
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(index_lines))
    
    print()
    print(f"Successfully exported {exported_count} conversations")
    print(f"Index file: {index_path}")


if __name__ == "__main__":
    export_all_transcripts()
