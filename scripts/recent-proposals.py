#!/usr/bin/env python3
"""
Recent Proposals Utility

Quick script to show recently created proposal files in your workspace.
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict

def find_proposal_files(workspace: Path = Path.cwd()) -> List[Dict]:
    """Find all proposal files in the workspace."""
    proposal_files = []
    extensions = ['.md', '.mdx', '.txt']

    for root, dirs, files in os.walk(workspace):
        # Skip hidden directories
        dirs[:] = [d for d in dirs if not d.startswith('.')]

        for file in files:
            if any(file.lower().endswith(ext) for ext in extensions):
                file_path = Path(root) / file
                stat = file_path.stat()

                proposal_files.append({
                    'name': file,
                    'path': str(file_path),
                    'modified': datetime.fromtimestamp(stat.st_mtime),
                    'size': stat.st_size
                })

    # Sort by modification time (newest first)
    proposal_files.sort(key=lambda x: x['modified'], reverse=True)
    return proposal_files

def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

def main():
    """Main entry point."""
    # Look for proposal files in current directory and subdirectories
    files = find_proposal_files()

    if not files:
        print("No proposal files found in current workspace.")
        print("Run: proposal-engine new --type <template>")
        sys.exit(0)

    print(f"\n📋 Found {len(files)} proposal file(s):\n")
    print("=" * 80)

    for i, f in enumerate(files[:20], 1):  # Show max 20
        print(f"\n{i}. {f['name']}")
        print(f"   Path: {f['path']}")
        print(f"   Modified: {f['modified'].strftime('%Y-%m-%d %H:%M')}")
        print(f"   Size: {format_size(f['size'])}")

    if len(files) > 20:
        print(f"\n... and {len(files) - 20} more file(s).")

    print("\n" + "=" * 80)
    print("\nTip: Use 'proposal-engine build <file> --output <format>' to compile proposals.")

if __name__ == '__main__':
    main()
