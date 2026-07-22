
function updateQty(productId, action) {
    console.log("Sending data:", productId, action); // Console me check karne ke liye

    fetch('/update_cart_quantity', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ product_id: productId, action: action })
    })
    .then(response => response.json())
    .then(data => {
        console.log("Response from server:", data); // Check server feedback
        
        if (data.success) {
            if (data.new_quantity === 0) {
                // Row delete karna jab quantity 0 ho jaye
                document.getElementById(`product-row-${productId}`).remove();
                if (data.subtotal === 0) { window.location.reload(); }
            } else {
                // Screen par quantity live change karna
                document.getElementById(`qty-${productId}`).innerText = data.new_quantity;
            }
            
            // Side Summary Card totals update karna
            document.getElementById('summary-subtotal').innerText = '₹ ' + data.subtotal;
            document.getElementById('summary-gst').innerText = '₹ ' + data.gst;
            document.getElementById('summary-total').innerText = '₹ ' + data.grand_total;
        } else {
            alert("Error: " + data.message);
        }
    })
    .catch(error => console.error('Error details:', error));
}
