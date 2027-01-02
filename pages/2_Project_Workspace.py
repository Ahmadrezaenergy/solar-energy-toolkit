"""Dedicated project management page for Solar Energy Toolkit."""
import json

import streamlit as st

from project_workspace import (
    add_revision,
    empty_workspace,
    list_revisions,
    merge_workspaces,
    validate_workspace,
)

st.set_page_config(
    page_title="Project Workspace · Solar Energy Toolkit",
    page_icon="📁",
    layout="wide",
)

if "project_workspace" not in st.session_state:
    st.session_state["project_workspace"] = empty_workspace()

st.title("📁 Project Workspace")
st.caption("Manage design records, compare revisions, and move project archives between sessions.")

nav_left, nav_right = st.columns([1, 3])
with nav_left:
    st.page_link("app.py", label="← Back to Design Studio", icon="☀️")
with nav_right:
    st.caption("Session projects are temporary until you export the JSON archive.")

workspace = st.session_state["project_workspace"]
current_data = st.session_state.get("current_project_data")

summary = (current_data or {}).get("report_summary", {})
metric_cols = st.columns(4)
metric_cols[0].metric("Saved projects", len(workspace.get("projects", {})))
metric_cols[1].metric(
    "Saved revisions",
    sum(len(p.get("revisions", [])) for p in workspace.get("projects", {}).values()),
)
metric_cols[2].metric(
    "Current design energy",
    f"{summary.get('daily_wh', 0):,.0f} Wh/day" if summary else "Not available",
)
metric_cols[3].metric(
    "Current PV estimate",
    f"{summary.get('pv_w', 0):,.0f} W" if summary else "Not available",
)

st.divider()
st.subheader("Save current design")
if current_data:
    project = current_data.get("project", {})
    st.write(f"**{project.get('project_name') or 'Untitled project'}**")
    st.caption(
        f"{project.get('project_id') or 'No project ID'} · "
        f"{project.get('project_location') or 'Location not specified'} · "
        f"{project.get('design_stage') or 'Stage not specified'}"
    )
    if st.button("Save current design as a new revision", type="primary", use_container_width=True):
        try:
            updated_workspace, project_key, revision_number = add_revision(workspace, current_data)
            st.session_state["project_workspace"] = updated_workspace
            st.success(f"Saved revision {revision_number} for {project.get('project_name') or project_key}.")
            st.rerun()
        except ValueError as exc:
            st.error(f"Could not save project: {exc}")
else:
    st.info("Open Design Studio and complete a design to save its current inputs here.")

st.divider()
st.subheader("Project archive")
with st.expander("Import / export workspace", expanded=True):
    uploaded = st.file_uploader("Import workspace archive (.json)", type=["json"], key="workspace_archive_upload")
    if uploaded is not None:
        try:
            imported = validate_workspace(json.loads(uploaded.getvalue().decode("utf-8")))
            st.session_state["project_workspace"] = merge_workspaces(
                st.session_state["project_workspace"], imported
            )
            st.success("Workspace imported and merged.")
            st.rerun()
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            st.error(f"Could not import workspace: {exc}")
    st.download_button(
        "Export all projects and revisions (JSON)",
        data=json.dumps(st.session_state["project_workspace"], indent=2, ensure_ascii=False),
        file_name="solar_energy_project_workspace.json",
        mime="application/json",
        use_container_width=True,
    )

st.divider()
st.subheader("Saved project revisions")
workspace = st.session_state["project_workspace"]
revision_options = list_revisions(workspace)
if revision_options:
    labels = {
        f"{item['project_key']}::{item['revision_index']}":
        f"{item['project_name']} · {item['revision_label']} · {item['saved_at']}"
        for item in revision_options
    }
    selected = st.selectbox(
        "Choose a project revision",
        list(labels.keys()),
        format_func=lambda value: labels[value],
        key="workspace_revision_selector",
    )
    selected_info = next(
        item for item in revision_options
        if f"{item['project_key']}::{item['revision_index']}" == selected
    )
    project_record = workspace["projects"][selected_info["project_key"]]
    st.caption(
        f"Project ID: {selected_info['project_id'] or 'Not specified'} · "
        f"{len(project_record['revisions'])} revision(s) in this project."
    )
    details = selected_info["data"].get("report_summary", {})
    if details:
        detail_cols = st.columns(4)
        detail_cols[0].metric("Daily energy", f"{details.get('daily_wh', 0):,.0f} Wh")
        detail_cols[1].metric("PV array", f"{details.get('pv_w', 0):,.0f} W")
        detail_cols[2].metric("Battery", f"{details.get('battery_ah', 0):,.0f} Ah")
        detail_cols[3].metric("Inverter", f"{details.get('inverter_va', 0):,.0f} VA")
    if st.button("Open revision in Design Studio", use_container_width=True):
        st.session_state["pending_project_restore"] = selected_info["data"]
        st.switch_page("app.py")
else:
    st.info("No saved revisions yet. Save a design above to create the first project record.")

st.warning(
    "Storage notice: project records remain in the active Streamlit session. "
    "Export the JSON archive before closing or refreshing the session if you need a durable backup."
)
