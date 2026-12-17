#!/usr/bin/env python
# PlumHound (phReportIndexer.py) - Build Index of Reports (jobs)
# https://github.com/PlumHound/PlumHound
# License GNU GPL3

#Python Libraries
from datetime import date

from tabulate import tabulate
from jinja2 import Environment, FileSystemLoader

#Plumhound Modules
from lib.phLoggy import Loggy as Loggy
from lib.phSeverity import CATEGORY_SEVERITY

env = Environment(
    loader=FileSystemLoader("template")
)
idx = env.get_template("index.html.j2")

def ReportIndexer(verbose,Processed_Results_List, OutPathFile, HTMLHeader, HTMLFooter, HTMLCSS):
    Loggy(verbose,900, "------ENTER: REPORT INDEXER-----")

    list_KeysList = ["Title", "Count", "Further Details"]
    Title = "Full Report Details"

    Loggy(verbose,200, "Beginning Output HTML:" + OutPathFile)

    counts = {"Critical" : 0, "High" : 0, "Medium" : 0, "Low" : 0, "Info" : 0}

    
    for entry in Processed_Results_List:
        cat = entry[4] if len(entry) > 4 else "Uncategorized"
        count = entry[1]
        sev = CATEGORY_SEVERITY.get(cat, "Info")
        if count > 0:
            counts[sev] = counts.get(sev, 0) + 1

    badges = ""
    for level in ["Critical", "High", "Medium", "Low", "Info"]:
        badges += f'<span class="sev-badge sev-{level.lower()}">{level}: {counts[level]}</span>'
    severity_bar_str = f'<div class="severity-summary">{badges}</div>'
    
    total = sum(counts.values())
    segments = ""
    if total > 0:
        for level in ["Critical", "High", "Medium", "Low", "Info"]:
            if counts[level] > 0:
                width = counts[level] / total * 100
                segments += f'<div class="sev-seg sev-{level.lower()}" style="width:{width}%;" title="{level}: {counts[level]}"></div>'
    proportional_bar_str = f'<div class="severity-bar">{segments}</div>'
    
    for entry in Processed_Results_List:
        if entry[3] == "HTML":
            filename = entry[2]
            entry[2] = "<a href=\"" + filename + "\">Details</a>"
        elif entry[3] == "CSV":
            filename = entry[2]
            entry[2] = "<a href=\"" + filename + "\">CSV</a>"
        elif entry[3] == "HTMLCSV":
            filename = entry[2]
            entry[2] = "<a href=\"" + filename + ".html\">Details</a> - <a href=\"" + filename + ".csv\">CSV</a> "
        #Remove the unnecessary 4th item to correct the keys
        del entry[4]
        del entry[3]
    dic = []
    for task in Processed_Results_List:
        dic.append({"title": task[0], "count": task[1], "details": task[2]})
    


    HTMLCSS_str = ""
    HTMLHeader_str = ""
    HTMLFooter_str = ""
    HTMLPre_str = "<HTML><head>"
    HTMLMId_str = "</head><Body>"
    HTMLEnd_str = "</body></html>"
    if HTMLHeader:
        with open(HTMLHeader) as header:
            HTMLHeader_str = header.read()
        HTMLHeader_str = ReplaceHTMLReportVars(HTMLHeader_str, Title)

    if HTMLFooter:
        with open(HTMLFooter) as footer:
            HTMLFooter_str = footer.read()
        HTMLFooter_str = ReplaceHTMLReportVars(HTMLFooter_str, Title)

    if HTMLCSS:
        with open(HTMLCSS) as css:
            HTMLCSS_str = css.read()

    Loggy(verbose,500, "File Writing " + OutPathFile)
    output = idx.render(css=HTMLCSS_str, header=HTMLHeader_str, footer=HTMLFooter_str, counts=counts, tasks=dic)
    fsys = open(OutPathFile, "w")
    fsys.write(output)
    fsys.close()
    Loggy(verbose,110, "Full index report written to " + OutPathFile)
    return True
    Loggy(verbose,900, "------EXIT: REPORT INDEXER-----")


def ReplaceHTMLReportVars(InputStr, Title):
    sOutPut = InputStr.replace("--------PH_TITLE-------", str(Title))
    sOutPut = sOutPut.replace("--------PH_DATE-------", str(date.today()))
    return sOutPut
