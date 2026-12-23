import streamlit as st
import json
from agent import run, DEMO
st.set_page_config(page_title='Meeting Action Planner',layout="wide")
st.title('Meeting Action Planner')
st.caption('Extract explicitly structured action items, detect owners/deadlines, and prepare a review queue.')
st.info("Offline deterministic baseline by default. Optional local-model planner changes allowed tool order only. No external side effects.")
case=st.text_area("Case JSON",json.dumps(DEMO,indent=2),height=300)
model=st.text_input("Installed local Ollama model (optional)")
if st.button("Run workflow",type="primary"):
    try:
        result=run(json.loads(case),model or None)
        if result["status"]=="complete":
            st.success("Workflow completed")
        else:
            st.warning("Workflow status: "+result["status"])
        st.subheader("Execution trace")
        st.dataframe(result["trace"],width="stretch")
        st.subheader("Result")
        st.json(result["state"])
        st.download_button("Download result JSON",json.dumps(result,indent=2),"result.json","application/json")
    except (ValueError,TypeError) as exc:
        st.error(str(exc))
