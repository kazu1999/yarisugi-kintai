import React from 'react'
import ReactDOM from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import { App } from './screens/App'
import { Login } from './screens/Login'
import { Register } from './screens/Register'
import { Master } from './screens/Master'
import { Attendance } from './screens/Attendance'
import { AttendanceList } from './screens/AttendanceList'
import { Preview } from './screens/Preview'
import './styles.css'

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: <Login /> },
      { path: 'register', element: <Register /> },
      { path: 'master', element: <Master /> },
      { path: 'attendance', element: <Attendance /> },
      { path: 'attendance/list', element: <AttendanceList /> },
      { path: 'preview', element: <Preview /> },
    ],
  },
])

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
)
