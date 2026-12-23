"""Rebuild all Ready sounds and the audit table. No playback."""
import os
for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import foley, reports, impacts, transients, check
if __name__=='__main__':
    check.sources()
    foley.build()
    reports.build()
    impacts.build()
    transients.build()
    check.verify()
    check.rapid()
