"""Runs check_cables.py on the mock-up. Use: STYLE=bridge .venv/bin/python design/mockups/cables_mockup.py all|server"""
import sys,os,runpy; sys.path[:0]=[os.getcwd(),'design/mockups']; sys.dont_write_bytecode=True
g=sys.argv[1]; import corner_lock
sys.argv=['check_cables.py','tall',g+'-full','slide']; runpy.run_path('check_cables.py',run_name='__main__')
