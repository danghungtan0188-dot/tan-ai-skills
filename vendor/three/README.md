# Three.js 0.187.0 (bản đặt sẵn cho HyperFrames)

Lấy nguyên từ gói npm chính thức `three@0.187.0` (giấy phép MIT, xem `LICENSE`). Đặt sẵn để cảnh 3D render offline,
không phụ thuộc CDN, mỗi lần render cho cùng một kết quả.

Dùng trong `index.html` của HyperFrames (chép thư mục này vào `assets/three/` của dự án):

```html
<script type="importmap">{ "imports": { "three": "./assets/three/three.module.js" } }</script>
<script type="module">
  import * as THREE from "three";
</script>
```

Remotion: dùng gói `three`, `@remotion/three`, `@react-three/fiber` đã cài trong `remotion-studio/`.

Lưu ý máy: WebGL nặng, máy dễ quá nhiệt — mỗi video chỉ 1–2 cảnh 3D ngắn, render 1 luồng, ưu tiên thấp.
