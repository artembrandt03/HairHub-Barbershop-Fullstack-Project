console.log('Script is loaded!');

    // change innerHTML of the right column
    function setRightColumnHTML(html) {
      const container = document.getElementById('userJsonContainer');
      container.innerHTML = html;
    }
    // fetch from the routes for api 
    function loadUsers() {
      fetch('/api/users')
        .then(res => res.json())
        .then(data => {
          const formattedJson = JSON.stringify(data, null, 2);
          setRightColumnHTML(formattedJson);
        })
        .catch(error => {
          setRightColumnHTML(`Error loading users: ${error.message}`);
        });
    }

    function loadAppointments() {
      fetch('/api/appointments') 
        .then(res => res.json())
        .then(data => {
          setRightColumnHTML(JSON.stringify(data, null, 2));
        })
        .catch(err => {
          setRightColumnHTML(`Error loading appointments: ${err.message}`);
        });
    }

    function loadReports() {
      fetch('/api/reports') // update path as needed
        .then(res => res.json())
        .then(data => {
          setRightColumnHTML(JSON.stringify(data, null, 2));
        })
        .catch(error => {
          setRightColumnHTML(`Error loading reports: ${error.message}`);
        });
    }

    function getUserById() {
      const id = document.getElementById('user_id').value;
      if (!id) return;
      fetch(`/api/users/${id}`)
        .then(response => {
          if (!response.ok) throw new Error('User not found');
          return response.json();
        })
        .then(data => {
          setRightColumnHTML(JSON.stringify(data, null, 2));
        })
        .catch(error => {
          setRightColumnHTML(`Error: ${error.message}`);
        });
    }
    
    function getAppointmentById() {
      const appointment_id = document.getElementById('appointment_id').value;
      if (!appointment_id) return;
      fetch(`/api/appointments/${appointment_id}`)
        .then(response => {
          if (!response.ok) throw new Error('Appointment not found');
          return response.json();
        })
        .then(data => {
          setRightColumnHTML(JSON.stringify(data, null, 2));
        })
        .catch(error => {
          setRightColumnHTML(`Error: ${error.message}`);
        });
    }
    
    function getReportById() {
      const report_id = document.getElementById('report_id').value;
      if (!report_id) return;
      fetch(`/api/reports/${report_id}`)
        .then(response => {
          if (!response.ok) throw new Error('Report not found');
          return response.json();
        })
        .then(data => {
          setRightColumnHTML(JSON.stringify(data, null, 2));
        })
        .catch(error => {
          setRightColumnHTML(`Error: ${error.message}`);
        });
    }

