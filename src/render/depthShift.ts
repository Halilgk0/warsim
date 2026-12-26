// Yüzeyi derinlikte öne alma: yerini değiştirmeden, arkasında kalan ince şeyin (gövde kenarı, pist yanındaki kar) önünde çizilir.
// Ekran kartının iki derinlik türünde ayrı yapılır (gameRenderer.ts makeRenderer): düz 24 bitlik derinlikte gl_Position.z, logaritmik
// derinlikte (telefonların bir kısmı, video kaydı) vFragDepth değişir; polygonOffset ikincisinde işlemez.

/** onBeforeCompile'da köşe gölgelendiricisine: `vertexShader.replace(...nearer('1.3'))`. metres: GLSL ifadesi (m); 0 ise dokunmaz. */
export const nearer = (metres: string): [string, string] => ['#include <logdepthbuf_vertex>', /* glsl */ `#include <logdepthbuf_vertex>
  #ifdef USE_LOGDEPTHBUF
    vFragDepth = max( 1.0, vFragDepth - ( ${metres} ) );
  #else
    if ( ( ${metres} ) > 0.0 ) {
      float nearW = max( gl_Position.w - ( ${metres} ), 1.0 );
      gl_Position.z = max( projectionMatrix[ 3 ][ 2 ] / nearW - projectionMatrix[ 2 ][ 2 ], - 0.999 ) * gl_Position.w;
    }
  #endif`];
