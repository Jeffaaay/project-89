"""Keep the original reaction audit outputs. Repeat only for the final movie trace."""
from pathlib import Path
s=Path(__file__).with_name('trace9.py').read_text()
s=s.replace("[(0.8,'trace.csv'),(0.6,'trace_0.6.csv')]","[(0.8,'phasealt.csv')]").replace("'trace_'","'movie_'").replace("'trace_peak'","'movie_peak'").replace("'trace_index'","'movie_index'")
exec(compile(s,'press9.py','exec'))
