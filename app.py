import streamlit as st

def main():  
    from src.ui.base_layout import style_base_layout
    style_base_layout()

    if 'login_type' not in st.session_state:
        st.session_state['login_type'] = None

    query_params = st.query_params
    if 'join_subject' in query_params and st.session_state['login_type'] is None:
        st.session_state['join_subject_id'] = query_params['join_subject']
        st.session_state['login_type'] = 'student'
        st.query_params.clear()

    match st.session_state['login_type']:
        case 'teacher':
            from src.screens.teacher_screen import teacher_screen
            teacher_screen()
        case 'student':
            from src.screens.student_screen import student_screen
            student_screen()
        case None:
            from src.screens.home_screen import home_screen
            home_screen()


if __name__ == "__main__":
    main()
