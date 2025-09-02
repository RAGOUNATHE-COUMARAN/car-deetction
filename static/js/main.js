const detectBtn = document.getElementById("detectBtn");
const saveBtn = document.getElementById("saveBtn");

detectBtn.addEventListener("click", async () => {
  const fileInput = document.getElementById("imageUpload");
  if (!fileInput.files.length) {
    alert("Please select an image first!");
    return;
  }

  const formData = new FormData();
  formData.append("image", fileInput.files[0]);

  try {
    const res = await fetch("/detect", {
      method: "POST",
      body: formData
    });
    const data = await res.json();

    document.getElementById("resultsCard").classList.remove("hidden");
    document.getElementById("plateNumber").textContent = data.plate || "-";
    document.getElementById("status").textContent = data.status || "No plate";

    if (data.image) {
      document.getElementById("resultImage").src = "data:image/jpeg;base64," + data.image;
    }

    if (data.status === "found") {
      document.getElementById("userDetails").classList.remove("hidden");
      document.getElementById("userName").textContent = data.name;
      document.getElementById("userPhone").textContent = data.phone;
      document.getElementById("userEmail").textContent = data.email;
      document.getElementById("saveCard").classList.add("hidden");
    } else if (data.status === "not_found") {
      document.getElementById("saveCard").classList.remove("hidden");
      document.getElementById("userDetails").classList.add("hidden");
    }
  } catch (err) {
    alert("Error detecting plate: " + err.message);
  }
});

saveBtn.addEventListener("click", async () => {
  const plate = document.getElementById("plateNumber").textContent;
  const name = document.getElementById("name").value;
  const phone = document.getElementById("phone").value;
  const email = document.getElementById("email").value;

  if (!plate || plate === "-") {
    alert("No plate detected to save!");
    return;
  }

  const res = await fetch("/save_details", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ plate, name, phone, email })
  });
  const data = await res.json();

  if (data.success) {
    alert("Details saved successfully!");
    document.getElementById("saveCard").classList.add("hidden");
  } else {
    alert("Error saving details: " + data.error);
  }
});
