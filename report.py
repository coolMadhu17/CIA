import pandas as pd


def save_report(results):

    df = pd.DataFrame(results)

    df.to_excel(

        "CIA_Report_July_14.xlsx",

        index=False

    )

    print("CIA_Report.xlsx Created")