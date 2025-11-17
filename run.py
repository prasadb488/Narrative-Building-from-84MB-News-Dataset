#!/usr/bin/env python3
"""
Simple wrapper for narrative builder - more robust for large datasets
"""

import json
import argparse
import sys
from pathlib import Path
from narrative_builder import NarrativeBuilder

def main():
    """Main entry point with better error handling."""
    parser = argparse.ArgumentParser(
        description='Build narratives from news dataset'
    )
    parser.add_argument(
        '--topic',
        type=str,
        required=True,
        help='Topic to extract narrative for'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        default='/Users/ajaykumarpagidipally/Documents/kautilya/kaus-3/14e9e4cc-9174-48da-ad02-abb1330b48fe.json',
        help='Path to news dataset JSON file'
    )
    parser.add_argument(
        '--min-rating',
        type=float,
        default=8.0,
        help='Minimum source rating threshold'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output file path (default: stdout)'
    )
    
    args = parser.parse_args()
    
    try:
        print(f"[*] Starting narrative builder for topic: {args.topic}", file=sys.stderr)
        
        # Create builder
        builder = NarrativeBuilder(args.dataset, args.min_rating)
        
        # Load dataset
        print(f"[*] Loading dataset...", file=sys.stderr)
        if not builder.load_dataset():
            print("[!] Failed to load dataset", file=sys.stderr)
            sys.exit(1)
        
        # Filter by topic
        print(f"[*] Filtering by topic...", file=sys.stderr)
        builder.filter_by_topic(args.topic)
        
        # Build narrative
        print(f"[*] Building narrative...", file=sys.stderr)
        narrative = builder.build_narrative()
        
        # Output
        output_json = json.dumps(narrative, indent=2, ensure_ascii=False)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_json)
            print(f"[+] Narrative saved to {args.output}", file=sys.stderr)
        else:
            print(output_json)
        
        print(f"[+] Done!", file=sys.stderr)
        
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"[!] Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
