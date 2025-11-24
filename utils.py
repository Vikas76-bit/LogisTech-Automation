"""
Utility functions for cross-platform console output
"""

# System encoding check (simplified)
import sys
import locale

# ASCII-only output symbols for cross-platform compatibility
SYMBOLS = {
    'building': '[WAREHOUSE]',
    'package': '[PKG]',
    'truck': '[TRUCK]',
    'checkmark': '[OK]',
    'cross': '[ERR]',
    'warning': '[WARN]',
    'arrow_rotate': '[PROC]',
    'mailbox': '[QUEUE]',
    'books': '[STACK]',
    'diamond': '>>',
    'search': '[SEARCH]',
    'rewind': '[UNDO]',
    'crystal_ball': '[PLAN]',
    'memo': '[LOG]',
    'clipboard': '[LIST]',
    'disk': '[DB]',
    'chart': '[STATS]',
    'database': '[DATA]',
    'target': '[GOAL]',
    'star': '[*]',
}


def get_symbol(name):
    """Get output symbol for cross-platform display"""
    return SYMBOLS.get(name, '')


def safe_print(*args, **kwargs):
    """Print with Unicode safety"""
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        # Fallback: remove non-ASCII characters
        safe_args = []
        for arg in args:
            if isinstance(arg, str):
                safe_args.append(arg.encode('ascii', 'replace').decode('ascii'))
            else:
                safe_args.append(arg)
        print(*safe_args, **kwargs)
