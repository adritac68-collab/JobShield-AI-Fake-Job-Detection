
console.log("JobShield AI is running!");

const description = document.querySelector(
    'textarea[name="description"]'
);

if (description) {
    description.addEventListener("input", function () {
        console.log(
            "Characters entered:", this.value.length
        );
    });
}
