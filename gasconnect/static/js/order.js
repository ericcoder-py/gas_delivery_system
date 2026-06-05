document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("orderForm");
    if (!form) return;

    const category = document.getElementById("category");
    const productSelect = document.getElementById("product_id");
    const brand = document.getElementById("gas_brand");
    const size = document.getElementById("cylinder_size");
    const type = document.getElementById("cylinder_type");
    const quantity = document.getElementById("quantity");
    const town = document.getElementById("town");
    const latitude = document.getElementById("latitude");
    const longitude = document.getElementById("longitude");
    const useLocationBtn = document.getElementById("useLocationBtn");

    let distanceKm = 0;
    let deliveryFee = 0;

    const productOptions = Array.from(productSelect.options);

    const formatMoney = (value) => `KES ${Number(value || 0).toLocaleString("en-KE", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })}`;

    const selectedOption = () => productSelect.options[productSelect.selectedIndex];

    const syncCategoryDefaults = () => {
        if (category.value === "Gas Refill") {
            type.value = "Refill";
        } else if (category.value === "New Cylinder") {
            type.value = "New Cylinder";
        } else if (category.value === "Gas Burner" || category.value === "Gas Griller") {
            brand.value = "";
            size.value = "";
            type.value = "";
        }

        const gasInputsDisabled = category.value === "Gas Burner" || category.value === "Gas Griller";
        [brand, size, type].forEach((field) => {
            field.disabled = gasInputsDisabled;
            field.closest(".col-md-4").classList.toggle("opacity-50", gasInputsDisabled);
        });
    };

    const optionMatches = (option) => {
        const categoryMatches = option.dataset.category === category.value;
        const brandMatches = !brand.value || option.dataset.brand === brand.value;
        const sizeMatches = !size.value || option.dataset.size === size.value;
        const typeMatches = !type.value || option.dataset.type === type.value;
        return categoryMatches && brandMatches && sizeMatches && typeMatches;
    };

    const filterProducts = () => {
        syncCategoryDefaults();
        let firstVisible = null;
        productOptions.forEach((option) => {
            const matches = optionMatches(option);
            option.hidden = !matches;
            option.disabled = !matches;
            if (matches && !firstVisible) firstVisible = option;
        });

        if (!firstVisible) {
            productOptions.forEach((option) => {
                const matches = option.dataset.category === category.value;
                option.hidden = !matches;
                option.disabled = !matches;
                if (matches && !firstVisible) firstVisible = option;
            });
        }

        if (firstVisible && selectedOption().disabled) {
            productSelect.value = firstVisible.value;
        }
        updateSummary();
    };

    const calculateDistance = async () => {
        try {
            const response = await fetch(form.dataset.distanceUrl, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    town: town.value,
                    latitude: latitude.value,
                    longitude: longitude.value
                })
            });
            if (!response.ok) return;
            const payload = await response.json();
            distanceKm = Number(payload.distance || 0);
            deliveryFee = Number(payload.delivery_fee || 0);
            updateSummary();
        } catch (error) {
            console.debug("Distance calculation failed", error);
        }
    };

    const updateSummary = () => {
        const option = selectedOption();
        const qty = Math.max(1, Number(quantity.value || 1));
        const unitPrice = Number(option?.dataset.price || 0);
        const isBuyback = option?.dataset.category === "Empty Cylinder Purchase";
        const productCost = (isBuyback ? -unitPrice : unitPrice) * qty;
        const total = productCost + deliveryFee;
        const stock = Number(option?.dataset.stock || 0);

        document.getElementById("distanceDisplay").value = distanceKm.toFixed(2);
        document.getElementById("deliveryFeeDisplay").value = formatMoney(deliveryFee);
        document.getElementById("totalDisplay").value = formatMoney(total);
        document.getElementById("summaryProduct").textContent = option?.dataset.name || "-";
        document.getElementById("summaryQuantity").textContent = qty;
        document.getElementById("summaryProductCost").textContent = formatMoney(productCost);
        document.getElementById("summaryDeliveryCost").textContent = formatMoney(deliveryFee);
        document.getElementById("summaryDistance").textContent = `${distanceKm.toFixed(2)} KM`;
        document.getElementById("summaryTotal").textContent = formatMoney(total);

        const stockNotice = document.getElementById("stockNotice");
        if (stockNotice) {
            if (!isBuyback && stock < qty) {
                stockNotice.className = "alert alert-warning small mt-3 mb-0";
                stockNotice.textContent = `Only ${stock} item(s) currently in stock.`;
            } else if (isBuyback) {
                stockNotice.className = "alert alert-info small mt-3 mb-0";
                stockNotice.textContent = "Buyback orders show cylinder value as a credit.";
            } else {
                stockNotice.className = "alert alert-info small mt-3 mb-0";
                stockNotice.textContent = `${stock} item(s) available.`;
            }
        }
    };

    useLocationBtn?.addEventListener("click", () => {
        if (!navigator.geolocation) {
            useLocationBtn.textContent = "Location unavailable";
            return;
        }
        useLocationBtn.disabled = true;
        useLocationBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Locating';
        navigator.geolocation.getCurrentPosition(
            (position) => {
                latitude.value = position.coords.latitude;
                longitude.value = position.coords.longitude;
                useLocationBtn.disabled = false;
                useLocationBtn.innerHTML = '<i class="bi bi-check2-circle me-2"></i>Location Added';
                calculateDistance();
            },
            () => {
                useLocationBtn.disabled = false;
                useLocationBtn.innerHTML = '<i class="bi bi-crosshair me-2"></i>Use Current Location';
            },
            { enableHighAccuracy: true, timeout: 10000 }
        );
    });

    [category, brand, size, type].forEach((field) => field.addEventListener("change", filterProducts));
    [productSelect, quantity].forEach((field) => field.addEventListener("change", updateSummary));
    town.addEventListener("change", calculateDistance);
    town.addEventListener("blur", calculateDistance);

    filterProducts();
    calculateDistance();
});
