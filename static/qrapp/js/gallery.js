const { useState } = React;

function Gallery({ images }) {

  const [active, setActive] = useState(0);
  const [selected, setSelected] = useState([]);

  if (!images || !images.length) return null;

  function toggleSelect(img) {
    setSelected(prev => {
      let updated;

      if (prev.includes(img.id)) {
        updated = prev.filter(i => i !== img.id);
      } else {
        updated = [...prev, img.id];
      }

      document.getElementById("selectedImages").value =
        JSON.stringify(updated);

      return updated;
    });
  }

  return (
    <>
      {/* MAIN IMAGE */}
      <div style={{ textAlign: "center", marginBottom: "12px" }}>
        <img
          src={images[active].url}
          onClick={() => window.open(images[active].url, "_blank")}
          style={{
            width: "100%",
            maxHeight: "260px",
            objectFit: "contain",
            borderRadius: "14px",
            cursor: "zoom-in"
          }}
        />
      </div>

      {/* THUMBNAILS */}
      <div style={{
        display: "flex",
        gap: "8px",
        justifyContent: "center",
        overflowX: "auto"
      }}>
        {images.map((img, i) => (
          <img
            key={img.id}
            src={img.url}
            onClick={() => setActive(i)}
            onDoubleClick={() => toggleSelect(img)}
            className={selected.includes(img.id) ? "thumb selected" : "thumb"}
            style={{
              width: "52px",
              height: "52px",
              objectFit: "cover",
              borderRadius: "8px",
              cursor: "pointer"
            }}
          />
        ))}
      </div>
    </>
  );
}

window.Gallery = Gallery;
