"""
Topic-Specific Hard-Tier Challenge Practice Problem Sets (EN, KN, HI)
=====================================================================
Strictly grounded in LearnLoop's existing Study Notes across all 14 VTU topics.
Each topic features 3 exam-grade Hard problems:
  1. Conceptual Challenge + Step-by-Step Analytical Explanation
  2. Numerical / Analytical Problem + Step-by-Step Trace / Calculation
  3. Design / Synthesis Problem + Optimized Code / Circuit / Logic Realization

Every solution is wrapped in a collapsible :::solution[Show | Hide] block
rendered into a theme-matched <details>/<summary> card by render_notes_markdown().
"""

from data.grounded_svg_diagrams import (
    SVG_NUM_HARD,
    SVG_BOOL_HARD,
    SVG_GATE_MEDIUM,
    SVG_COMB_EASY,
    SVG_OHM_HARD,
    SVG_SP_HARD,
    SVG_MN_HARD,
)

SOL_EN = ":::solution[Show Step-by-Step Solution | Hide Solution]"
SOL_KN = ":::solution[ಹಂತ-ಹಂತದ ಪರಿಹಾರವನ್ನು ತೋರಿಸಿ | ಪರಿಹಾರವನ್ನು ಮರೆಮಾಡಿ]"
SOL_HI = ":::solution[चरण-दर-चरण समाधान दिखाएं | समाधान छिपाएं]"
SOL_END = ":::"


def _doc(heading: str, body: str) -> str:
    return f"# {heading}\n\n{body.strip()}\n"


CHALLENGE_PRACTICE_SETS = {
    # =========================================================================
    # SUBJECT 1: C PROGRAMMING
    # =========================================================================
    "Arrays in C": {
        "title": "Challenge Practice Problem Set: Arrays in C",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಸಿ ಪ್ರೋಗ್ರಾಮಿಂಗ್‌ನಲ್ಲಿ ಅರೇಗಳು",
        "title_hi": "चुनौती अभ्यास समस्या सेट: सी में ऐरे (Arrays in C)",
        "desc": "Hard-tier array decay, 2D row/column-major addressing, and O(N) in-place algorithm problems with step-by-step solutions.",
        "desc_kn": "ಅರೇ ಡಿಕೇ, 2D ರೋ/ಕಾಲಂ-ಮೇಜರ್ ವಿಳಾಸ ಲೆಕ್ಕಾಚಾರ ಮತ್ತು O(N) ಇನ್-ಪ್ಲೇಸ್ ಅಲ್ಗಾರಿದಮ್ ಸವಾಲುಗಳು.",
        "desc_hi": "ऐरे डिके, 2D रो/कॉलम-मेजर एड्रेसिंग और O(N) इन-प्लेस एल्गोरिथम पर आधारित कठिन स्तर की अभ्यास समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Arrays in C",
            f"""### Problem 1: Conceptual Challenge (Array Decay & Pointer-to-Array)
Explain why passing `int mat[3][4]` to a helper function written as `void process(int **p)` produces undefined behavior or a compiler type error, whereas `void process(int (*p)[4])` works cleanly. Connect your explanation to `sizeof` behavior after array decay.

{SOL_EN}
- **Step 1 — Array Decay Rule:** When an array expression is passed to a function, it decays to a pointer to its **first element**, not a pointer-to-pointer.
- **Step 2 — 2D Element Type:** In `int mat[3][4]`, each element `mat[i]` is itself a 1D array of 4 integers (`int [4]`). Therefore `mat` decays to type `int (*)[4]` (pointer to a row of 4 `int`s), **not** `int **`.
- **Step 3 — Stride Mismatch:** Incrementing `int **q` (`q + 1`) advances by `sizeof(int *)` bytes (4 or 8 bytes), whereas incrementing `int (*p)[4]` (`p + 1`) advances by `4 * sizeof(int)` = 16 bytes (one full row). Dereferencing `int **` reads integer data as a memory address, causing a segmentation fault.
- **Step 4 — Loss of Size:** Inside a function receiving a decayed pointer, `sizeof(p)` returns the size of the pointer (`8` bytes on 64-bit), not the original array size, so dimension `N` must always be passed separately.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Row-Major vs Column-Major Stride)
An integer matrix `int A[5][6]` starts at Base Address $B = 4000$ with $w = 4$ bytes per `int`. Compute the exact byte addresses of `A[3][4]` in **Row-Major Order** (C standard) and **Column-Major Order**, then find the address difference $|\\text{{Addr}}_{{\\text{{Row}}}} - \\text{{Addr}}_{{\\text{{Col}}}}|$.

{SOL_EN}
- **Step 1 — Identify Parameters:** Rows $R = 5$, Columns $C = 6$, indices $i = 3, j = 4$, Base $B = 4000$, element size $w = 4$ bytes.
- **Step 2 — Row-Major Address (C Standard):**
  $$\\text{{Addr}}_{{\\text{{Row}}}} = B + ((i \\times C) + j) \\times w = 4000 + ((3 \\times 6) + 4) \\times 4 = 4000 + 22 \\times 4 = 4088$$
- **Step 3 — Column-Major Address:**
  $$\\text{{Addr}}_{{\\text{{Col}}}} = B + ((j \\times R) + i) \\times w = 4000 + ((4 \\times 5) + 3) \\times 4 = 4000 + 23 \\times 4 = 4092$$
- **Step 4 — Difference:** $|4088 - 4092| = 4$ bytes (1 integer offset).
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (O(N) In-Place Array Rotation)
Design a C function `void rotateLeft(int arr[], int n, int k)` that rotates an array left by `k` positions in **$O(N)$ time** and **$O(1)$ auxiliary space** using the triple-reversal technique, handling `k >= n` safely without out-of-bounds access.

{SOL_EN}
- **Step 1 — Normalize Rotation Count:** Compute `k = k % n` (if `n <= 1` or `k == 0`, return immediately).
- **Step 2 — Reversal Decomposition:** Split `arr` into `[0..k-1]` and `[k..n-1]`:
  1. Reverse subarray `[0, k - 1]`
  2. Reverse subarray `[k, n - 1]`
  3. Reverse entire array `[0, n - 1]`
- **Step 3 — Trace on `arr = {10, 20, 30, 40, 50}`, `k = 2`:**
  - Reverse `[0..1]`: `{20, 10, 30, 40, 50}`
  - Reverse `[2..4]`: `{20, 10, 50, 40, 30}`
  - Reverse `[0..4]`: `{30, 40, 50, 10, 20}` (Exact left rotation by 2!)
- **Step 4 — Complete Optimized C Implementation:**
```c
#include <stdio.h>

static void reverseRange(int arr[], int left, int right) {{
    while (left < right) {{
        int tmp = arr[left];
        arr[left++] = arr[right];
        arr[right--] = tmp;
    }}
}}

void rotateLeft(int arr[], int n, int k) {{
    if (n <= 1) return;
    k = ((k % n) + n) % n;
    if (k == 0) return;
    reverseRange(arr, 0, k - 1);
    reverseRange(arr, k, n - 1);
    reverseRange(arr, 0, n - 1);
}}
```
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಸಿ ಪ್ರೋಗ್ರಾಮಿಂಗ್‌ನಲ್ಲಿ ಅರೇಗಳು (Arrays in C)",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Array Decay ಮತ್ತು Pointer-to-Array)
`int mat[3][4]` ಎಂಬ 2D ಅರೇಯನ್ನು `void process(int **p)` ಫಂಕ್ಷನ್‌ಗೆ ಪಾಸ್ ಮಾಡಿದಾಗ ಕಂಪೈಲರ್ ದೋಷ ಅಥವಾ undefined behavior ಏಕೆ ಉಂಟಾಗುತ್ತದೆ, ಆದರೆ `void process(int (*p)[4])` ಏಕೆ ಸರಿಯಾಗಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ ಎಂಬುದನ್ನು ಅರೇ ಡಿಕೇ (Array Decay) ಮತ್ತು `sizeof` ನಿಯಮದೊಂದಿಗೆ ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಅರೇ ಡಿಕೇ ನಿಯಮ:** ಅರೇಯನ್ನು ಫಂಕ್ಷನ್‌ಗೆ ಪಾಸ್ ಮಾಡಿದಾಗ ಅದು ತನ್ನ ಮೊದಲ ಅಂಶದ ಪಾಯಿಂಟರ್ ಆಗಿ ಪರಿವರ್ತನೆಗೊಳ್ಳುತ್ತದೆ.
- **ಹಂತ 2 — 2D ಅಂಶದ ಪ್ರಕಾರ:** `int mat[3][4]` ನಲ್ಲಿ ಪ್ರತಿ ಸಾಲು `int [4]` ಆಗಿದೆ. ಆದ್ದರಿಂದ `mat` ಎಂಬುದು `int (*)[4]` (4 `int` ಗಳ ಸಾಲಿಗೆ ಪಾಯಿಂಟರ್) ಆಗಿ ಡಿಕೇ ಆಗುತ್ತದೆ, `int **` ಆಗಲ್ಲ.
- **ಹಂತ 3 — ಸ್ಟ್ರೈಡ್ ವ್ಯತ್ಯಾಸ:** `int (*p)[4]` ನಲ್ಲಿ `p + 1` ಮಾಡಿದರೆ $4 \\times 4 = 16$ ಬೈಟ್‌ಗಳು (ಒಂದು ಪೂರ್ಣ ಸಾಲು) ಮುಂದಕ್ಕೆ ಹೋಗುತ್ತದೆ. ಆದರೆ `int **` ಕೇವಲ ಪಾಯಿಂಟರ್ ಗಾತ್ರದಷ್ಟು ಮುಂದೆ ಹೋಗಿ ಡೇಟಾವನ್ನು ವಿಳಾಸವೆಂದು ತಪ್ಪಾಗಿ ಓದುತ್ತದೆ.
- **ಹಂತ 4 — ಗಾತ್ರದ ನಷ್ಟ:** ಡಿಕೇ ಆದ ನಂತರ ಫಂಕ್ಷನ್ ಒಳಗೆ `sizeof(p)` ಕೇವಲ ಪಾಯಿಂಟರ್ ಗಾತ್ರವನ್ನು ನೀಡುತ್ತದೆ; ಆದ್ದರಿಂದ ಗಾತ್ರ `n` ಅನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಪಾಸ್ ಮಾಡಬೇಕು.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ಸಂಖ್ಯಾತ್ಮಕ ವಿಶ್ಲೇಷಣೆ (Row-Major ಮತ್ತು Column-Major ವಿಳಾಸ)
`int A[5][6]` ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ನ ಬೇಸ್ ವಿಳಾಸ $B = 4000$ ಮತ್ತು `int` ಗಾತ್ರ $w = 4$ ಬೈಟ್‌ಗಳಾಗಿದ್ದರೆ, `A[3][4]` ಅಂಶದ **Row-Major** ಮತ್ತು **Column-Major** ವಿಳಾಸಗಳನ್ನು ಹಾಗೂ ಅವುಗಳ ನಡುವಿನ ವ್ಯತ್ಯಾಸವನ್ನು ಲೆಕ್ಕಹಾಕಿ.

{SOL_KN}
- **ಹಂತ 1 — ನಿಯತಾಂಕಗಳು:** $R = 5, C = 6, i = 3, j = 4, B = 4000, w = 4$.
- **ಹಂತ 2 — Row-Major ವಿಳಾಸ (C ಮಾನದಂಡ):**
  $$\\text{{Addr}}_{{\\text{{Row}}}} = 4000 + ((3 \\times 6) + 4) \\times 4 = 4000 + 22 \\times 4 = 4088$$
- **ಹಂತ 3 — Column-Major ವಿಳಾಸ:**
  $$\\text{{Addr}}_{{\\text{{Col}}}} = 4000 + ((4 \\times 5) + 3) \\times 4 = 4000 + 23 \\times 4 = 4092$$
- **ಹಂತ 4 — ವ್ಯತ್ಯಾಸ:** $|4088 - 4092| = 4$ ಬೈಟ್‌ಗಳು.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ ಮತ್ತು ಸಂಯೋಜನೆ ($O(N)$ ಇನ್-ಪ್ಲೇಸ್ ಅರೇ ರೊಟೇಶನ್)
ಹೆಚ್ಚುವರಿ ಅರೇ ಬಳಸದೆ $O(N)$ ಸಮಯ ಮತ್ತು $O(1)$ ಸ್ಥಳದಲ್ಲಿ `k` ಸ್ಥಾನಗಳಷ್ಟು ಎಡಕ್ಕೆ ತಿರುಗಿಸುವ (Left Rotate) `rotateLeft(int arr[], int n, int k)` C ಫಂಕ್ಷನ್ ವಿನ್ಯಾಸಗೊಳಿಸಿ (`k >= n` ಗಡಿ ಷರತ್ತನ್ನು ನಿರ್ವಹಿಸಿ).

{SOL_KN}
- **ಹಂತ 1 — `k` ಸಾಮಾನ್ಯೀಕರಣ:** `k = k % n` ಲೆಕ್ಕಹಾಕಿ (`n <= 1` ಅಥವಾ `k == 0` ಇದ್ದರೆ ತಕ್ಷಣ ಹಿಂತಿರುಗಿ).
- **ಹಂತ 2 — 3-ಹಂತದ ರಿವರ್ಸಲ್ ತಂತ್ರ:**
  1. `[0, k - 1]` ಭಾಗವನ್ನು ರಿವರ್ಸ್ ಮಾಡಿ
  2. `[k, n - 1]` ಭಾಗವನ್ನು ರಿವರ್ಸ್ ಮಾಡಿ
  3. ಸಂಪೂರ್ಣ `[0, n - 1]` ಅರೇಯನ್ನು ರಿವರ್ಸ್ ಮಾಡಿ
- **ಹಂತ 3 — C ಕೋಡ್ ಅನುಷ್ಠಾನ:**
```c
#include <stdio.h>

static void reverseRange(int arr[], int left, int right) {{
    while (left < right) {{
        int tmp = arr[left];
        arr[left++] = arr[right];
        arr[right--] = tmp;
    }}
}}

void rotateLeft(int arr[], int n, int k) {{
    if (n <= 1) return;
    k = ((k % n) + n) % n;
    if (k == 0) return;
    reverseRange(arr, 0, k - 1);
    reverseRange(arr, k, n - 1);
    reverseRange(arr, 0, n - 1);
}}
```
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: सी में ऐरे (Arrays in C)",
            f"""### समस्या 1: वैचारिक चुनौती (Array Decay और Pointer-to-Array)
समझाएं कि `int mat[3][4]` को `void process(int **p)` फ़ंक्शन में पास करने पर कंपाइलर त्रुटि या undefined behavior क्यों आता है, जबकि `void process(int (*p)[4])` सही काम करता है। इसे ऐरे डिके और `sizeof` व्यवहार से जोड़ें।

{SOL_HI}
- **चरण 1 — ऐरे डिके नियम:** फ़ंक्शन में पास करने पर ऐरे अपने पहले तत्व के पॉइंटर में बदल (decay) जाता है।
- **चरण 2 — 2D तत्व का प्रकार:** `int mat[3][4]` का प्रत्येक तत्व 4 `int` का एक 1D ऐरे (`int [4]`) है। इसलिए `mat` का प्रकार `int (*)[4]` होता है, न कि `int **`।
- **चरण 3 — स्ट्राइड अंतर:** `p + 1` करने पर `int (*)[4]` पूरे 16 बाइट्स (एक पंक्ति) आगे बढ़ता है, जबकि `int **` केवल पॉइंटर आकार आगे बढ़कर डेटा को गलत पते की तरह पढ़ लेता है।
- **चरण 4 — आकार की हानि:** डिके के बाद फ़ंक्शन के अंदर `sizeof(p)` केवल पॉइंटर का आकार लौटाता है, इसलिए ऐरे की लंबाई अलग से पास करनी पड़ती है।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (Row-Major बनाम Column-Major)
यदि `int A[5][6]` का बेस एड्रेस $B = 4000$ और `int` आकार $w = 4$ बाइट्स है, तो `A[3][4]` का **Row-Major** और **Column-Major** एड्रेस तथा उनके बीच का अंतर ज्ञात करें।

{SOL_HI}
- **चरण 1 — पैरामीटर:** $R = 5, C = 6, i = 3, j = 4, B = 4000, w = 4$।
- **चरण 2 — Row-Major एड्रेस (C मानक):**
  $$\\text{{Addr}}_{{\\text{{Row}}}} = 4000 + ((3 \\times 6) + 4) \\times 4 = 4000 + 22 \\times 4 = 4088$$
- **चरण 3 — Column-Major एड्रेस:**
  $$\\text{{Addr}}_{{\\text{{Col}}}} = 4000 + ((4 \\times 5) + 3) \\times 4 = 4000 + 23 \\times 4 = 4092$$
- **चरण 4 — अंतर:** $|4088 - 4092| = 4$ बाइट्स।
{SOL_END}

---

### समस्या 3: डिज़ाइन एवं संश्लेषण ($O(N)$ इन-प्लेस ऐरे रोटेशन)
अतिरिक्त ऐरे के बिना $O(N)$ समय और $O(1)$ स्पेस में ऐरे को `k` स्थान बाईं ओर घुमाने के लिए `rotateLeft(int arr[], int n, int k)` सी फ़ंक्शन लिखें (`k >= n` को सुरक्षित रूप से संभालें)।

{SOL_HI}
- **चरण 1 — `k` का सामान्यीकरण:** `k = ((k % n) + n) % n` निकालें (`n <= 1` या `k == 0` पर तुरंत लौटें)।
- **चरण 2 — ट्रिपल रिवर्सल एल्गोरिदम:**
  1. `[0, k - 1]` को पलटें
  2. `[k, n - 1]` को पलटें
  3. पूरे `[0, n - 1]` को पलटें
- **चरण 3 — अनुकूलित सी कोड:**
```c
#include <stdio.h>

static void reverseRange(int arr[], int left, int right) {{
    while (left < right) {{
        int tmp = arr[left];
        arr[left++] = arr[right];
        arr[right--] = tmp;
    }}
}}

void rotateLeft(int arr[], int n, int k) {{
    if (n <= 1) return;
    k = ((k % n) + n) % n;
    if (k == 0) return;
    reverseRange(arr, 0, k - 1);
    reverseRange(arr, k, n - 1);
    reverseRange(arr, 0, n - 1);
}}
```
{SOL_END}"""
        ),
    },

    "Pointers and Memory": {
        "title": "Challenge Practice Problem Set: Pointers and Memory",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಪಾಯಿಂಟರ್‌ಗಳು ಮತ್ತು ಮೆಮೊರಿ",
        "title_hi": "चुनौती अभ्यास समस्या सेट: पॉइंटर्स और मेमोरी",
        "desc": "Hard-tier const-correctness, dangling pointer hazards, pointer arithmetic traces, and safe heap allocation challenges.",
        "desc_kn": "const ಪಾಯಿಂಟರ್, ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಪಾಯಿಂಟರ್, ಪಾಯಿಂಟರ್ ಅಂಕಗಣಿತ ಮತ್ತು ಸುರಕ್ಷಿತ ಹೀಪ್ ಮೆಮೊರಿ ಹಂಚಿಕೆ ಸವಾಲುಗಳು.",
        "desc_hi": "const पॉइंटर्स, डैंगलिंग पॉइंटर जोखिम, पॉइंटर अंकगणित और सुरक्षित डायनेमिक मेमोरी प्रबंधन की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Pointers and Memory",
            f"""### Problem 1: Conceptual Challenge (`const` Placement & Dangling Pointers)
Distinguish precisely between `const int *p` and `int * const p`, and explain how returning `&localVar` from a helper function creates a **dangling pointer** while forgetting `free(ptr)` creates a **memory leak**.

{SOL_EN}
- **Step 1 — Read Declarations Right-to-Left:**
  - `const int *p`: `p` is a **mutable pointer** to a **constant `int`**. You can reassign `p = &y;` but `*p = 10;` is illegal.
  - `int * const p`: `p` is a **constant pointer** to a **mutable `int`**. You can write `*p = 10;` but `p = &y;` fails to compile.
- **Step 2 — Dangling Stack Pointer:** Returning `&localVar` returns the address of an activation frame that is popped when the function exits; dereferencing it reads corrupted stack memory. Returning heap memory (`malloc`/`calloc`) or static storage avoids this.
- **Step 3 — Dangling Heap Pointer vs Memory Leak:** Calling `free(ptr)` releases the heap block while `ptr` still holds the old address (dangling pointer — fix via `ptr = NULL;`). Losing the last pointer before calling `free(ptr)` orphans the block (memory leak).
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Pointer Arithmetic & Double-Pointer Trace)
Trace the exact output of the C snippet below assuming `sizeof(int) == 4` and array `arr` begins at address `0x1000`:
```c
int arr[] = {{10, 20, 30, 40, 50}};
int *p = arr + 1;
int *q = arr + 4;
printf("%td %d %d\\n", q - p, *(p + 2), (*q)--);
```

{SOL_EN}
- **Step 1 — Initial Addresses:** `arr` starts at `0x1000`.
  - `p = arr + 1` points to `0x1004` (`arr[1] == 20`).
  - `q = arr + 4` points to `0x1010` (`arr[4] == 50`).
- **Step 2 — Pointer Subtraction (`q - p`):** Pointer subtraction divides the byte difference by `sizeof(int)`:
  $$(0\\text{{x}}1010 - 0\\text{{x}}1004) / 4 = 12 / 4 = 3$$
- **Step 3 — Scaled Dereference (`*(p + 2)`):** `p + 2` is `arr + 3` (`0x100C`), so `*(p + 2) == 40`.
- **Step 4 — Post-Decrement Precedence (`(*q)--`):** Parentheses force dereference first (`*q == 50`), prints `50`, and then decrements `arr[4]` from `50` to `49`.
- **Final Output:** `3 40 50` (and afterward `arr[4] == 49`).
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Safe Dynamic 2D Matrix & Cleanup via `int ***`)
Write a modular C routine `int allocateMatrix(int ***mat, int rows, int cols)` that allocates a `rows x cols` integer matrix using `calloc`, safely rolls back partial allocations on `NULL` failure (zero leaks), and provides `freeMatrix(int ***mat, int rows)` that nullifies the caller's pointer.

{SOL_EN}
- **Step 1 — Why `int ***`:** To modify the caller's `int **grid` pointer (setting it on allocation and resetting to `NULL` on free), the function receives `&grid` of type `int ***`.
- **Step 2 — Rollback Guarantee:** If `calloc` fails on row `i`, free rows `0..i-1` and the row-pointer array before returning `-1`.
- **Step 3 — Complete C Implementation:**
```c
#include <stdlib.h>

int allocateMatrix(int ***mat, int rows, int cols) {{
    if (!mat || rows <= 0 || cols <= 0) return -1;
    int **grid = (int **)calloc((size_t)rows, sizeof(int *));
    if (!grid) return -1;

    for (int i = 0; i < rows; i++) {{
        grid[i] = (int *)calloc((size_t)cols, sizeof(int));
        if (!grid[i]) {{
            for (int r = 0; r < i; r++) free(grid[r]);
            free(grid);
            *mat = NULL;
            return -1;
        }}
    }}
    *mat = grid;
    return 0;
}}

void freeMatrix(int ***mat, int rows) {{
    if (!mat || !*mat) return;
    for (int i = 0; i < rows; i++) free((*mat)[i]);
    free(*mat);
    *mat = NULL;
}}
```
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಪಾಯಿಂಟರ್‌ಗಳು ಮತ್ತು ಮೆಮೊರಿ (Pointers & Memory)",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (`const` ನಿಯಮ ಮತ್ತು ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಪಾಯಿಂಟರ್)
`const int *p` ಮತ್ತು `int * const p` ನಡುವಿನ ನಿಖರ ವ್ಯತ್ಯಾಸವನ್ನು ತಿಳಿಸಿ ಹಾಗೂ ಫಂಕ್ಷನ್‌ನಿಂದ `&localVar` ಹಿಂತಿರುಗಿಸುವುದರಿಂದ ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಪಾಯಿಂಟರ್ ಮತ್ತು `free(ptr)` ಮರೆತರೆ ಮೆಮೊರಿ ಲೀಕ್ ಹೇಗೆ ಉಂಟಾಗುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಬಲದಿಂದ ಎಡಕ್ಕೆ ಓದಿ:**
  - `const int *p`: ಸ್ಥಿರ ಮೌಲ್ಯಕ್ಕೆ ಬದಲಾಯಿಸಬಹುದಾದ ಪಾಯಿಂಟರ್ (`p = &y` ಸರಿ, `*p = 10` ತಪ್ಪು).
  - `int * const p`: ಬದಲಾಯಿಸಬಹುದಾದ ಮೌಲ್ಯಕ್ಕೆ ಸ್ಥಿರ ಪಾಯಿಂಟರ್ (`*p = 10` ಸರಿ, `p = &y` ತಪ್ಪು).
- **ಹಂತ 2 — ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಪಾಯಿಂಟರ್:** ಫಂಕ್ಷನ್ ಮುಗಿದಾಗ ಸ್ಥಳೀಯ ವೇರಿಯೇಬಲ್‌ನ ಸ್ಟ್ಯಾಕ್ ಫ್ರೇಮ್ ಅಳಿಸಲ್ಪಡುತ್ತದೆ. `free(ptr)` ನಂತರ `ptr = NULL` ಮಾಡದಿದ್ದರೆ ಅದೂ ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಆಗುತ್ತದೆ.
- **ಹಂತ 3 — ಮೆಮೊರಿ ಲೀಕ್:** ಹೀಪ್ ಮೆಮೊರಿಯನ್ನು `free()` ಮಾಡದೇ ಪಾಯಿಂಟರ್ ಕಳೆದುಕೊಂಡರೆ ಆ ಮೆಮೊರಿ ಮರುಬಳಕೆಗೆ ಸಿಗದೆ ವ್ಯರ್ಥವಾಗುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಟ್ರೇಸ್ (ಪಾಯಿಂಟರ್ ಅಂಕಗಣಿತ)
`sizeof(int) == 4` ಮತ್ತು `arr` ವಿಳಾಸ `0x1000` ಆಗಿದ್ದರೆ ಕೆಳಗಿನ ಕೋಡ್‌ನ ಔಟ್‌ಪುಟ್ ಕಂಡುಹಿಡಿಯಿರಿ:
```c
int arr[] = {{10, 20, 30, 40, 50}};
int *p = arr + 1;
int *q = arr + 4;
printf("%td %d %d\\n", q - p, *(p + 2), (*q)--);
```

{SOL_KN}
- **ಹಂತ 1 — ವಿಳಾಸಗಳು:** `p = arr + 1` (`0x1004`, ಮೌಲ್ಯ `20`), `q = arr + 4` (`0x1010`, ಮೌಲ್ಯ `50`).
- **ಹಂತ 2 — ವ್ಯತ್ಯಾಸ (`q - p`):** $(0\\text{{x}}1010 - 0\\text{{x}}1004) / 4 = 12 / 4 = 3$ ಅಂಶಗಳು.
- **ಹಂತ 3 — `*(p + 2)`:** `arr[3] = 40`.
- **ಹಂತ 4 — `(*q)--`:** ಮೊದಲು `*q` (`50`) ಮುದ್ರಿಸಿ ನಂತರ `arr[4]` ಅನ್ನು `49` ಕ್ಕೆ ಇಳಿಸುತ್ತದೆ.
- **ಅಂತಿಮ ಔಟ್‌ಪುಟ್:** `3 40 50`.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ (ಸುರಕ್ಷಿತ 2D ಹೀಪ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಮತ್ತು Rollback Cleanup)
`calloc` ಬಳಸಿ `rows x cols` ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಹಂಚಿಕೆ ಮಾಡುವ ಹಾಗೂ ವಿಫಲವಾದಾಗ ಮೆಮೊರಿ ಲೀಕ್ ಇಲ್ಲದೆ ಸ್ವಚ್ಛಗೊಳಿಸಿ ಕಾಲರ್ ಪಾಯಿಂಟರ್ ಅನ್ನು `NULL` ಮಾಡುವ `allocateMatrix` ಮತ್ತು `freeMatrix` ಬರೆಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1 — `int ***` ಬಳಕೆ:** ಕಾಲರ್‌ನ `int **grid` ಅನ್ನು ನೇರವಾಗಿ ಬದಲಾಯಿಸಲು `&grid` (`int ***`) ಅಗತ್ಯ.
- **ಹಂತ 2 — C ಕೋಡ್:**
```c
#include <stdlib.h>

int allocateMatrix(int ***mat, int rows, int cols) {{
    if (!mat || rows <= 0 || cols <= 0) return -1;
    int **grid = (int **)calloc((size_t)rows, sizeof(int *));
    if (!grid) return -1;
    for (int i = 0; i < rows; i++) {{
        grid[i] = (int *)calloc((size_t)cols, sizeof(int));
        if (!grid[i]) {{
            for (int r = 0; r < i; r++) free(grid[r]);
            free(grid);
            *mat = NULL;
            return -1;
        }}
    }}
    *mat = grid;
    return 0;
}}

void freeMatrix(int ***mat, int rows) {{
    if (!mat || !*mat) return;
    for (int i = 0; i < rows; i++) free((*mat)[i]);
    free(*mat);
    *mat = NULL;
}}
```
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: पॉइंटर्स और मेमोरी (Pointers & Memory)",
            f"""### समस्या 1: वैचारिक चुनौती (`const` नियम और डैंगलिंग पॉइंटर)
`const int *p` और `int * const p` के बीच अंतर स्पष्ट करें, तथा बताएं कि `&localVar` वापस करने से डैंगलिंग पॉइंटर और `free(ptr)` भूलने से मेमोरी लीक कैसे होता है।

{SOL_HI}
- **चरण 1 — दाएं से बाएं नियम:**
  - `const int *p`: परिवर्तनीय पॉइंटर जो स्थिर मान की ओर इशारा करता है (`p = &y` मान्य, `*p = 10` अमान्य)।
  - `int * const p`: स्थिर पॉइंटर जो परिवर्तनीय मान की ओर इशारा करता है (`*p = 10` मान्य, `p = &y` अमान्य)।
- **चरण 2 — डैंगलिंग पॉइंटर:** फ़ंक्शन समाप्त होते ही स्टैक फ़्रेम नष्ट हो जाता है। `free(ptr)` के बाद `ptr = NULL` न करना भी डैंगलिंग पॉइंटर बनाता है।
- **चरण 3 — मेमोरी लीक:** हीप मेमोरी को `free()` किए बिना पॉइंटर खो देना मेमोरी लीक कहलाता है।
{SOL_END}

---

### समस्या 2: विश्लेषणात्मक ट्रेस (पॉइंटर अंकगणित)
यदि `sizeof(int) == 4` और `arr` का पता `0x1000` है, तो निम्न कोड का आउटपुट बताएं:
```c
int arr[] = {{10, 20, 30, 40, 50}};
int *p = arr + 1;
int *q = arr + 4;
printf("%td %d %d\\n", q - p, *(p + 2), (*q)--);
```

{SOL_HI}
- **चरण 1 — प्रारंभिक पते:** `p = arr + 1` (`0x1004`, मान `20`), `q = arr + 4` (`0x1010`, मान `50`)।
- **चरण 2 — `q - p`:** $(0\\text{{x}}1010 - 0\\text{{x}}1004) / 4 = 12 / 4 = 3$।
- **चरण 3 — `*(p + 2)`:** `arr[3] = 40`।
- **चरण 4 — `(*q)--`:** पहले `50` प्रिंट होता है, फिर `arr[4]` घटकर `49` हो जाता है।
- **अंतिम आउटपुट:** `3 40 50`।
{SOL_END}

---

### समस्या 3: डिज़ाइन (सुरक्षित 2D हीप मैट्रिक्स आवंटन)
`calloc` से `rows x cols` मैट्रिक्स आवंटित करने और विफलता पर रोलबैक करने वाले `allocateMatrix(int ***mat, int rows, int cols)` तथा `freeMatrix` फ़ंक्शन लिखें।

{SOL_HI}
- **चरण 1 — `int ***` कारण:** कॉलर के `int **grid` पॉइंटर को संशोधित करने और `NULL` सेट करने के लिए त्रि-पॉइंटर (`&grid`) आवश्यक है।
- **चरण 2 — सी कोड:**
```c
#include <stdlib.h>

int allocateMatrix(int ***mat, int rows, int cols) {{
    if (!mat || rows <= 0 || cols <= 0) return -1;
    int **grid = (int **)calloc((size_t)rows, sizeof(int *));
    if (!grid) return -1;
    for (int i = 0; i < rows; i++) {{
        grid[i] = (int *)calloc((size_t)cols, sizeof(int));
        if (!grid[i]) {{
            for (int r = 0; r < i; r++) free(grid[r]);
            free(grid);
            *mat = NULL;
            return -1;
        }}
    }}
    *mat = grid;
    return 0;
}}

void freeMatrix(int ***mat, int rows) {{
    if (!mat || !*mat) return;
    for (int i = 0; i < rows; i++) free((*mat)[i]);
    free(*mat);
    *mat = NULL;
}}
```
{SOL_END}"""
        ),
    },

    "Functions and Recursion": {
        "title": "Challenge Practice Problem Set: Functions and Recursion",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಫಂಕ್ಷನ್‌ಗಳು ಮತ್ತು ರಿಕರ್ಷನ್",
        "title_hi": "चुनौती अभ्यास समस्या सेट: फ़ंक्शन और रिकर्शन",
        "desc": "Hard-tier stack frame overhead, exponential-to-linear memoization, and binary recursion design problems.",
        "desc_kn": "ಕಾಲ್ ಸ್ಟ್ಯಾಕ್ ಓವರ್‌ಹೆಡ್, $O(2^n)$ ನಿಂದ $O(n)$ ಮೆಮೊಯಿಜೇಶನ್ ಮತ್ತು ದ್ವಿಮಾನ ಎಕ್ಸ್‌ಪೋನೆನ್ಶಿಯೇಶನ್ ಸವಾಲುಗಳು.",
        "desc_hi": "कॉल स्टैक फ्रेम, रिकरेंस कॉम्प्लेक्सिटी, मेमोइजेशन और फास्ट बाइनरी एक्सपोनेंशिएशन समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Functions and Recursion",
            f"""### Problem 1: Conceptual Challenge (Activation Records & Exponential Blowup)
Explain why naive recursive Fibonacci `fib(n) = fib(n-1) + fib(n-2)` exhibits $O(\\phi^n)$ time complexity despite requiring only $O(n)$ call stack depth, and identify the exact mechanism by which a missing base case causes a Stack Overflow.

{SOL_EN}
- **Step 1 — Overlapping Subproblems:** `fib(5)` calls `fib(4)` and `fib(3)`; `fib(4)` redundantly recomputes `fib(3)`, `fib(2)`, etc., producing an exponential binary recursion tree of $\\approx \\phi^n$ nodes ($\\phi \\approx 1.618$).
- **Step 2 — Call Stack Depth vs Time:** Only **one root-to-leaf path** resides on the execution stack simultaneously because left-child frames pop before right-child frames are pushed, bounding peak stack frames to $n$.
- **Step 3 — Stack Overflow Mechanism:** Each call pushes an **Activation Record (Stack Frame)** storing parameters, local variables, and the return address. Without a reachable base case, frames accumulate past the fixed OS stack segment (`SIGSEGV`).
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Static Variable & Recursion Tree Trace)
Trace the exact printed output of `mystery(4)`:
```c
int mystery(int n) {{
    static int calls = 0;
    calls++;
    if (n <= 1) return calls;
    int r = mystery(n / 2);
    printf("%d:%d ", n, calls);
    return r + n;
}}
```
Assume the caller prints the final return value of `mystery(4)`.

{SOL_EN}
- **Step 1 — Forward Calls (Stack Push):**
  - Call 1: `mystery(4)` $\\implies$ `calls = 1` (waits on `mystery(2)`)
  - Call 2: `mystery(2)` $\\implies$ `calls = 2` (waits on `mystery(1)`)
  - Call 3: `mystery(1)` $\\implies$ `calls = 3`, hits `n <= 1`, returns `calls = 3`.
- **Step 2 — Unwinding (Stack Pop):** Remember `calls` is `static`, shared across all invocations, so its value remains `3` during unwinding!
  - In `mystery(2)`: `r = 3`, prints `2:3 `, returns `3 + 2 = 5`.
  - In `mystery(4)`: `r = 5`, prints `4:3 `, returns `5 + 4 = 9`.
- **Final Output:** `2:3 4:3 ` and return value **`9`**.
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Modular Fast Exponentiation & Memoized DP)
Write a recursive C function `long long fastPowMod(long long base, long long exp, long long mod)` with $O(\\log \\text{{exp}})$ time using binary exponentiation (`T(n) = T(n/2) + O(1)`), avoiding overflow during squaring.

{SOL_EN}
- **Step 1 — Recurrence Justification:** Writing $a^n = (a^{{n/2}})^2$ for even $n$ and $a \\cdot (a^{{\\lfloor n/2 \\rfloor}})^2$ for odd $n$ halves `exp` at every call, giving depth $O(\\log n)$ instead of $O(n)$.
- **Step 2 — Complete C Implementation:**
```c
long long fastPowMod(long long base, long long exp, long long mod) {{
    if (mod == 1) return 0;
    if (exp == 0) return 1;
    base %= mod;
    long long half = fastPowMod(base, exp / 2, mod);
    long long sq = (half * half) % mod;
    return (exp % 2 == 0) ? sq : (sq * base) % mod;
}}
```
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಫಂಕ್ಷನ್‌ಗಳು ಮತ್ತು ರಿಕರ್ಷನ್",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Activation Records ಮತ್ತು $O(\\phi^n)$ ಸಂಕೀರ್ಣತೆ)
ಮೂಲ ರಿಕರ್ಸಿವ್ ಫಿಬೊನಾಚಿ `fib(n)` ಕೇವಲ $O(n)$ ಕಾಲ್ ಸ್ಟ್ಯಾಕ್ ಆಳವನ್ನು ಬಳಸಿದರೂ $O(\\phi^n)$ ಸಮಯವನ್ನು ಏಕೆ ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ ಮತ್ತು ಬೇಸ್ ಕೇಸ್ ತಪ್ಪಿದಾಗ Stack Overflow ಹೇಗೆ ಸಂಭವಿಸುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಅತಿಕ್ರಮಿಸುವ ಉಪ-ಸಮಸ್ಯೆಗಳು (Overlapping Subproblems):** `fib(4)` ಮತ್ತು `fib(3)` ಒಂದೇ ಉಪ-ಸಮಸ್ಯೆಗಳನ್ನು ಪದೇ ಪದೇ ಲೆಕ್ಕಹಾಕುವುದರಿಂದ ಕರೆಗಳ ಸಂಖ್ಯೆ $\\approx \\phi^n$ ಗೆ ಘಾತೀಯವಾಗಿ ಬೆಳೆಯುತ್ತದೆ.
- **ಹಂತ 2 — ಸ್ಟ್ಯಾಕ್ ಆಳ vs ಸಮಯ:** ಒಂದೇ ಸಮಯದಲ್ಲಿ ಕೇವಲ ಒಂದು ಮೂಲ-ದಿಂದ-ಎಲೆಯ ಮಾರ್ಗವು ಸ್ಟ್ಯಾಕ್‌ನಲ್ಲಿರುವುದರಿಂದ ಗರಿಷ್ಠ ಆಳ $O(n)$ ಮಾತ್ರ.
- **ಹಂತ 3 — ಸ್ಟ್ಯಾಕ್ ಓವರ್‌ಫ್ಲೋ:** ಬೇಸ್ ಕೇಸ್ ಇಲ್ಲದಿದ್ದರೆ ಅಂತ್ಯವಿಲ್ಲದ Activation Record ಗಳು ಸ್ಟ್ಯಾಕ್ ಮೆಮೊರಿಯನ್ನು ತುಂಬಿ ಪ್ರೋಗ್ರಾಂ ಕ್ರ್ಯಾಶ್ ಆಗುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಟ್ರೇಸ್ (`static` ವೇರಿಯೇಬಲ್ ಮತ್ತು ರಿಕರ್ಷನ್)
`mystery(4)` ಕರೆ ಮಾಡಿದಾಗ ಮುದ್ರಿತವಾಗುವ ಔಟ್‌ಪುಟ್ ಮತ್ತು ಹಿಂತಿರುಗಿಸುವ ಮೌಲ್ಯವನ್ನು ಕಂಡುಹಿಡಿಯಿರಿ:
```c
int mystery(int n) {{
    static int calls = 0;
    calls++;
    if (n <= 1) return calls;
    int r = mystery(n / 2);
    printf("%d:%d ", n, calls);
    return r + n;
}}
```

{SOL_KN}
- **ಹಂತ 1 — ಫಾರ್ವರ್ಡ್ ಕರೆಗಳು:** `mystery(4)` (`calls=1`) $\\to$ `mystery(2)` (`calls=2`) $\\to$ `mystery(1)` (`calls=3`, ಹಿಂತಿರುಗಿಸುವುದು `3`).
- **ಹಂತ 2 — ಅನ್‌ವೈಂಡಿಂಗ್:** `calls` ಸ್ಟ್ಯಾಟಿಕ್ ಆಗಿರುವುದರಿಂದ ಮೌಲ್ಯ `3` ಸ್ಥಿರವಾಗಿರುತ್ತದೆ.
  - `mystery(2)`: `2:3 ` ಮುದ್ರಿಸಿ `3 + 2 = 5` ಹಿಂತಿರುಗಿಸುತ್ತದೆ.
  - `mystery(4)`: `4:3 ` ಮುದ್ರಿಸಿ `5 + 4 = 9` ಹಿಂತಿರುಗಿಸುತ್ತದೆ.
- **ಅಂತಿಮ ಔಟ್‌ಪುಟ್:** `2:3 4:3 ` ಮತ್ತು ಮೌಲ್ಯ **`9`**.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ ($O(\\log n)$ ಬೈನರಿ ಎಕ್ಸ್‌ಪೋನೆನ್ಶಿಯೇಶನ್)
$T(n) = T(n/2) + O(1)$ ತತ್ವವನ್ನು ಬಳಸಿ $O(\\log \\text{{exp}})$ ಸಮಯದಲ್ಲಿ $(base^{{exp}}) \\bmod mod$ ಲೆಕ್ಕಹಾಕುವ ರಿಕರ್ಸಿವ್ C ಫಂಕ್ಷನ್ `fastPowMod` ಬರೆಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1 — ತರ್ಕ:** `exp` ಅನ್ನು ಪ್ರತಿ ಹಂತದಲ್ಲೂ ಅರ್ಧಕ್ಕೆ (`exp / 2`) ಇಳಿಸಿ ವರ್ಗ ಮಾಡುವ ಮೂಲಕ ಆಳವನ್ನು $O(\\log n)$ ಗೆ ತರಲಾಗುತ್ತದೆ.
- **ಹಂತ 2 — C ಕೋಡ್:**
```c
long long fastPowMod(long long base, long long exp, long long mod) {{
    if (mod == 1) return 0;
    if (exp == 0) return 1;
    base %= mod;
    long long half = fastPowMod(base, exp / 2, mod);
    long long sq = (half * half) % mod;
    return (exp % 2 == 0) ? sq : (sq * base) % mod;
}}
```
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: फ़ंक्शन और रिकर्शन",
            f"""### समस्या 1: वैचारिक चुनौती (Activation Records और $O(\\phi^n)$ जटिलता)
समझाएं कि सरल रिकर्सिव फिबोनाची `fib(n)` केवल $O(n)$ कॉल स्टैक गहराई के बावजूद $O(\\phi^n)$ समय क्यों लेता है और बेस केस न होने पर Stack Overflow कैसे होता है।

{SOL_HI}
- **चरण 1 — ओवरलैपिंग सबप्रॉब्लम्स:** `fib(n-1)` और `fib(n-2)` एक ही मानों की बार-बार गणना करते हैं, जिससे कॉल ट्री $\\approx \\phi^n$ तक बढ़ जाता है।
- **चरण 2 — स्टैक गहराई बनाम समय:** एक समय में स्टैक पर केवल एक ही शाखा सक्रिय रहती है, इसलिए अधिकतम स्टैक गहराई $O(n)$ होती है।
- **चरण 3 — Stack Overflow:** बेस केस न होने पर अनंत Activation Records स्टैक सेगमेंट को भर देते हैं।
{SOL_END}

---

### समस्या 2: विश्लेषणात्मक ट्रेस (`static` वैरिएबल और रिकर्शन)
`mystery(4)` कॉल करने पर प्रिंट होने वाला आउटपुट और रिटर्न मान ज्ञात करें:
```c
int mystery(int n) {{
    static int calls = 0;
    calls++;
    if (n <= 1) return calls;
    int r = mystery(n / 2);
    printf("%d:%d ", n, calls);
    return r + n;
}}
```

{SOL_HI}
- **चरण 1 — आगे की कॉल:** `mystery(4)` (`calls=1`) $\\to$ `mystery(2)` (`calls=2`) $\\to$ `mystery(1)` (`calls=3`, रिटर्न `3`)।
- **चरण 2 — स्टैक अनवाइंडिंग:** `calls` स्टैटिक होने के कारण `3` बना रहता है।
  - `mystery(2)`: `2:3 ` प्रिंट कर `3 + 2 = 5` लौटाता है।
  - `mystery(4)`: `4:3 ` प्रिंट कर `5 + 4 = 9` लौटाता है।
- **अंतिम आउटपुट:** `2:3 4:3 ` और रिटर्न मान **`9`**।
{SOL_END}

---

### समस्या 3: डिज़ाइन ($O(\\log n)$ बाइनरी एक्सपोनेंशिएशन)
$T(n) = T(n/2) + O(1)$ पुनरावृत्ति का उपयोग करके $O(\\log \\text{{exp}})$ समय में $(base^{{exp}}) \\bmod mod$ निकालने वाला रिकर्सिव सी फ़ंक्शन `fastPowMod` लिखें।

{SOL_HI}
- **चरण 1 — सिद्धांत:** सम `exp` पर वर्ग और विषम पर एक बार अतिरिक्त गुणा करके प्रत्येक चरण में समस्या आधी की जाती है।
- **चरण 2 — सी कोड:**
```c
long long fastPowMod(long long base, long long exp, long long mod) {{
    if (mod == 1) return 0;
    if (exp == 0) return 1;
    base %= mod;
    long long half = fastPowMod(base, exp / 2, mod);
    long long sq = (half * half) % mod;
    return (exp % 2 == 0) ? sq : (sq * base) % mod;
}}
```
{SOL_END}"""
        ),
    },

    "Control Flow and Loops": {
        "title": "Challenge Practice Problem Set: Control Flow and Loops",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಕಂಟ್ರೋಲ್ ಫ್ಲೋ ಮತ್ತು ಲೂಪ್‌ಗಳು",
        "title_hi": "चुनौती अभ्यास समस्या सेट: कंट्रोल फ्लो और लूप्स",
        "desc": "Hard-tier unsigned wraparound traps, short-circuit side-effect tracing, switch fallthrough, and structured nested loop synthesis.",
        "desc_kn": "ಅನ್‌ಸೈನ್ಡ್ ರ‍್ಯಾಪ್‌ಅರೌಂಡ್, ಶಾರ್ಟ್-ಸರ್ಕ್ಯೂಟ್ ಸೈಡ್-ಎಫೆಕ್ಟ್, switch ಫಾಲ್‌ಥ್ರೂ ಮತ್ತು ನೆಷ್ಟೆಡ್ ಲೂಪ್ ವಿನ್ಯಾಸ ಸವಾಲುಗಳು.",
        "desc_hi": "अनसाइंड रैपराउंड, शॉर्ट-सर्किट मूल्यांकन, स्विच फॉलथ्रू और नेस्टेड लूप डिज़ाइन की कठिन समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Control Flow and Loops",
            f"""### Problem 1: Conceptual Challenge (Unsigned Wraparound & Dangling-Else Binding)
Explain why `for (unsigned int i = 5; i >= 0; i--)` causes an infinite loop, and state the exact C grammar rule resolving a nested `if (a) if (b) x = 1; else x = 2;` without braces.

{SOL_EN}
- **Step 1 — Unsigned Wraparound:** Because `unsigned int` is always $\\ge 0$, when `i` reaches `0` and executes `i--`, modular arithmetic wraps it to `UINT_MAX` (`4294967295`), so `i >= 0` is permanently TRUE.
- **Step 2 — Dangling-Else Rule:** C binds every `else` to the **nearest unmatched preceding `if`**, regardless of indentation. Thus `else x = 2;` belongs to `if (b)`, **not** `if (a)`.
- **Step 3 — Safe Fixes:** Use post-decrement condition `while (i-- > 0)` or signed counter for downward loops, and always wrap `if/else` bodies in braces `{{ }}`.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Short-Circuit Evaluation & `switch` Fallthrough)
Trace the final values of `a`, `b`, `c`, and `score` after executing:
```c
int a = 0, b = 5, c = 2, score = 0;
if (++a == 1 || ++b > 5) score += 10;
if (a > 1 && ++c == 3) score += 20;
switch (a + c) {{
    case 2: score += 5;
    case 3: score += 7; break;
    default: score += 1;
}}
```

{SOL_EN}
- **Step 1 — Logical OR Short-Circuit (`||`):** `++a` increments `a` to `1`. Since `1 == 1` is TRUE, `++b > 5` is **skipped** (`b` stays `5`), and `score` becomes `10`.
- **Step 2 — Logical AND Short-Circuit (`&&`):** `a > 1` (`1 > 1`) is FALSE, so `++c == 3` is **skipped** (`c` stays `2`), and `score` stays `10`.
- **Step 3 — `switch` Fallthrough:** `a + c = 1 + 2 = 3`, jumping directly to `case 3:`: `score = 10 + 7 = 17`, then `break;` exits cleanly.
- **Final State:** `a = 1, b = 5, c = 2, score = 17`.
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Menu-Driven Loop & Single-Pass Prime Sieve Check)
Design a `do-while` interactive validation loop combined with an $O(\\sqrt{{n}})$ `for` loop (`6k ± 1` optimization) that validates positive integer inputs and classifies primes cleanly without `goto`.

{SOL_EN}
- **Step 1 — Input Validation:** `do-while` guarantees at least one prompt-and-check iteration until a positive integer is entered (`scanf` check prevents infinite loops on bad tokens).
- **Step 2 — $6k \\pm 1$ Primality Loop:** After checking `2` and `3`, all remaining prime divisors $> 3$ take form `6k - 1` (`i`) or `6k + 1` (`i + 2`) up to `i * i <= n`.
```c
#include <stdio.h>

int isPrimeFast(long long n) {{
    if (n <= 1) return 0;
    if (n <= 3) return 1;
    if (n % 2 == 0 || n % 3 == 0) return 0;
    for (long long i = 5; i * i <= n; i += 6) {{
        if (n % i == 0 || n % (i + 2) == 0) return 0;
    }}
    return 1;
}}

void interactivePrimeCheck(void) {{
    long long n = 0;
    do {{
        printf("Enter positive integer (>0): ");
        if (scanf("%lld", &n) != 1) return;
    }} while (n <= 0);
    printf("%lld is %s\\n", n, isPrimeFast(n) ? "PRIME" : "COMPOSITE/UNITY");
}}
```
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಕಂಟ್ರೋಲ್ ಫ್ಲೋ ಮತ್ತು ಲೂಪ್‌ಗಳು",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Unsigned Wraparound ಮತ್ತು Dangling-Else)
`for (unsigned int i = 5; i >= 0; i--)` ಅನಂತ ಲೂಪ್ ಏಕೆ ಆಗುತ್ತದೆ ಮತ್ತು ಬ್ರೇಸ್‌ಗಳಿಲ್ಲದ `if (a) if (b) x = 1; else x = 2;` ನಲ್ಲಿ `else` ಯಾವ `if` ಗೆ ಸೇರುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — Unsigned Wraparound:** `i = 0` ಆಗಿ `i--` ನಡೆದಾಗ `unsigned int` ಮೌಲ್ಯ `UINT_MAX` (`4294967295`) ಗೆ ಸುತ್ತುತ್ತದೆ; `i >= 0` ಯಾವಾಗಲೂ ಸತ್ಯವಾಗುತ್ತದೆ.
- **ಹಂತ 2 — Dangling-Else ನಿಯಮ:** C ಭಾಷೆಯಲ್ಲಿ `else` ಯಾವಾಗಲೂ ತನಗೆ ಅತ್ಯಂತ ಹತ್ತಿರದ ಹಿಂದಿನ `if` ಗೆ (`if (b)`) ಬಂಧಿಸಲ್ಪಡುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಟ್ರೇಸ್ (Short-Circuit & `switch` Fallthrough)
ಕೆಳಗಿನ ಕೋಡ್ ನಂತರ `a, b, c, score` ಅಂತಿಮ ಮೌಲ್ಯಗಳನ್ನು ಕಂಡುಹಿಡಿಯಿರಿ:
```c
int a = 0, b = 5, c = 2, score = 0;
if (++a == 1 || ++b > 5) score += 10;
if (a > 1 && ++c == 3) score += 20;
switch (a + c) {{
    case 2: score += 5;
    case 3: score += 7; break;
    default: score += 1;
}}
```

{SOL_KN}
- **ಹಂತ 1 (`||`):** `++a` ನಿಂದ `a = 1`, `1 == 1` ಸತ್ಯ; `++b` ರನ್ ಆಗುವುದಿಲ್ಲ (`b = 5`). `score = 10`.
- **ಹಂತ 2 (`&&`):** `a > 1` ಸುಳ್ಳು; `++c` ರನ್ ಆಗುವುದಿಲ್ಲ (`c = 2`).
- **ಹಂತ 3 (`switch`):** `a + c = 3` ನೇರವಾಗಿ `case 3:` ಗೆ ಜಿಗಿದು `score = 17` ಆಗಿ `break` ಆಗುತ್ತದೆ.
- **ಅಂತಿಮ ಮೌಲ್ಯಗಳು:** `a = 1, b = 5, c = 2, score = 17`.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ (`do-while` ಇನ್‌ಪುಟ್ ಪರಿಶೀಲನೆ ಮತ್ತು $6k \\pm 1$ ಪ್ರೈಮ್ ಲೂಪ್)
ಧನಾತ್ಮಕ ಸಂಖ್ಯೆಯನ್ನು ಪರಿಶೀಲಿಸುವ `do-while` ಲೂಪ್ ಮತ್ತು $O(\\sqrt{{n}})$ ವೇಗದ `isPrimeFast` ಫಂಕ್ಷನ್ ಬರೆಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1 — C ಕೋಡ್:**
```c
#include <stdio.h>

int isPrimeFast(long long n) {{
    if (n <= 1) return 0;
    if (n <= 3) return 1;
    if (n % 2 == 0 || n % 3 == 0) return 0;
    for (long long i = 5; i * i <= n; i += 6) {{
        if (n % i == 0 || n % (i + 2) == 0) return 0;
    }}
    return 1;
}}

void interactivePrimeCheck(void) {{
    long long n = 0;
    do {{
        printf("Enter positive integer (>0): ");
        if (scanf("%lld", &n) != 1) return;
    }} while (n <= 0);
    printf("%lld is %s\\n", n, isPrimeFast(n) ? "PRIME" : "COMPOSITE/UNITY");
}}
```
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: कंट्रोल फ्लो और लूप्स",
            f"""### समस्या 1: वैचारिक चुनौती (Unsigned Wraparound और Dangling-Else)
समझाएं कि `for (unsigned int i = 5; i >= 0; i--)` अनंत लूप क्यों बनता है, और बिना ब्रेस के `if (a) if (b) x = 1; else x = 2;` में `else` किस `if` से जुड़ता है।

{SOL_HI}
- **चरण 1 — Unsigned Wraparound:** `i = 0` के बाद `i--` करने पर मान `UINT_MAX` (`4294967295`) बन जाता है, जिससे `i >= 0` हमेशा सत्य रहता है।
- **चरण 2 — Dangling-Else नियम:** C में `else` हमेशा निकटतम पिछले `if` (`if (b)`) से जुड़ता है, चाहे इंडेंटेशन कुछ भी हो।
{SOL_END}

---

### समस्या 2: विश्लेषणात्मक ट्रेस (शॉर्ट-सर्किट और `switch` फॉलथ्रू)
निम्नलिखित कोड के बाद `a, b, c, score` के अंतिम मान निकालें:
```c
int a = 0, b = 5, c = 2, score = 0;
if (++a == 1 || ++b > 5) score += 10;
if (a > 1 && ++c == 3) score += 20;
switch (a + c) {{
    case 2: score += 5;
    case 3: score += 7; break;
    default: score += 1;
}}
```

{SOL_HI}
- **चरण 1 (`||`):** `++a` से `a = 1` (`1 == 1` सत्य), इसलिए `++b` नहीं चलता (`b = 5`), `score = 10`।
- **चरण 2 (`&&`):** `a > 1` असत्य है, इसलिए `++c` नहीं चलता (`c = 2`)।
- **चरण 3 (`switch`):** `a + c = 3` सीधे `case 3:` पर जाता है, `score = 10 + 7 = 17` होकर `break` होता है।
- **अंतिम मान:** `a = 1, b = 5, c = 2, score = 17`।
{SOL_HI.replace('दिखाएं | समाधान छिपाएं]', 'समाप्त]') if False else SOL_END}

---

### समस्या 3: डिज़ाइन (`do-while` सत्यापन और $6k \\pm 1$ प्राइम लूप)
धनात्मक इनपुट जांचने वाला `do-while` लूप और $O(\\sqrt{{n}})$ समय का `isPrimeFast` सी फ़ंक्शन लिखें।

{SOL_HI}
- **चरण 1 — सी कोड:**
```c
#include <stdio.h>

int isPrimeFast(long long n) {{
    if (n <= 1) return 0;
    if (n <= 3) return 1;
    if (n % 2 == 0 || n % 3 == 0) return 0;
    for (long long i = 5; i * i <= n; i += 6) {{
        if (n % i == 0 || n % (i + 2) == 0) return 0;
    }}
    return 1;
}}

void interactivePrimeCheck(void) {{
    long long n = 0;
    do {{
        printf("Enter positive integer (>0): ");
        if (scanf("%lld", &n) != 1) return;
    }} while (n <= 0);
    printf("%lld is %s\\n", n, isPrimeFast(n) ? "PRIME" : "COMPOSITE/UNITY");
}}
```
{SOL_END}"""
        ),
    },

    # =========================================================================
    # SUBJECT 2: DIGITAL ELECTRONICS
    # =========================================================================
    "Number Systems & Codes": {
        "title": "Challenge Practice Problem Set: Number Systems & Codes",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಸಂಖ್ಯಾ ಪದ್ಧತಿಗಳು ಮತ್ತು ಕೋಡ್‌ಗಳು",
        "title_hi": "चुनौती अभ्यास समस्या सेट: संख्या प्रणाली और कोड",
        "desc": "Hard-tier 2's complement overflow, Gray unit-distance encoding, and Hamming(7,4) single-bit error correction problems.",
        "desc_kn": "2's ಕಾಂಪ್ಲಿಮೆಂಟ್ ರೇಂಜ್, ಗ್ರೇ ಕೋಡ್, ಮತ್ತು ಹ್ಯಾಮಿಂಗ್ (7,4) ದೋಷ ತಿದ್ದುಪಡಿ ಸಿಂಡ್ರೋಮ್ ಸವಾಲುಗಳು.",
        "desc_hi": "2's कॉम्प्लीमेंट ओवरफ्लो, ग्रे कोड और हैमिंग (7,4) एकल-बिट त्रुटि सुधार की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Number Systems & Codes",
            f"""### Problem 1: Conceptual Challenge (2's Complement Zero Uniqueness & Gray Code)
Explain why $n$-bit 2's complement arithmetic yields an asymmetric range $[-2^{{n-1}}, +2^{{n-1}} - 1]$ with a unique zero, and why rotary shaft encoders require **Gray Code** rather than standard 8421 binary.

{SOL_EN}
- **Step 1 — Unique Zero in 2's Complement:** Inverting `0000` gives `1111`; adding `1` produces `1 0000`, whose 4-bit truncated result is `0000`. Eliminating the duplicate `-0` frees one extra negative pattern (`1000...0` = $-2^{{n-1}}$).
- **Step 2 — 8-Bit Example:** $n = 8 \\implies [-128, +127]$.
- **Step 3 — Gray Code Unit-Distance Property:** Adjacent Gray values differ in **exactly 1 bit** (e.g., `011` $\\to$ `010`), preventing transient multi-bit race glitches (`0111` $\\to$ `1000`) when optical sensors cross a boundary slightly asynchronously.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Hamming $(7,4)$ Syndrome Error Detection)
A 7-bit even-parity **Hamming $(7,4)$** codeword $D_7 D_6 D_5 P_4 D_3 P_2 P_1$ is received as **`1 0 1 0 0 0 1`** (bit 7 on the left, bit 1 on the right). Compute syndrome bits $(C_4, C_2, C_1)$ to locate and correct the single-bit error.

{SOL_EN}
{SVG_NUM_HARD}
- **Step 1 — Bit Position Mapping:**
  $D_7=1,\\; D_6=0,\\; D_5=1,\\; P_4=0,\\; D_3=0,\\; P_2=0,\\; P_1=1$.
- **Step 2 — Even-Parity Syndrome Checks:**
  - $C_1 = P_1 \\oplus D_3 \\oplus D_5 \\oplus D_7 = 1 \\oplus 0 \\oplus 1 \\oplus 1 = 1$ (odd 1s!)
  - $C_2 = P_2 \\oplus D_3 \\oplus D_6 \\oplus D_7 = 0 \\oplus 0 \\oplus 0 \\oplus 1 = 1$ (odd 1s!)
  - $C_4 = P_4 \\oplus D_5 \\oplus D_6 \\oplus D_7 = 0 \\oplus 1 \\oplus 0 \\oplus 1 = 0$ (even 1s)
- **Step 3 — Error Position:** $(C_4 C_2 C_1)_2 = (011)_2 = 3 \\implies$ **Bit position 3 ($D_3$)** is flipped!
- **Step 4 — Corrected Codeword:** Flip $D_3$ from `0` to `1` $\\implies$ **`1 0 1 0 1 0 1`** (4-bit data nibble $D_7 D_6 D_5 D_3 = 1011$).
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Hamming Parity Sizing & 9's/10's Excess-3 Proof)
Determine the minimum parity bits $p$ required to protect a $m = 16$-bit data word with Single-Error-Correcting Hamming code ($2^p \\ge m + p + 1$), and design the combinational Boolean conversion from 4-bit Binary $(B_3 B_2 B_1 B_0)$ to 4-bit **Gray Code** $(G_3 G_2 G_1 G_0)$ for $(1011)_2$.

{SOL_EN}
- **Step 1 — Minimum Parity Bits ($m = 16$):** Test $2^p \\ge 16 + p + 1 = 17 + p$:
  - $p = 4 \\implies 2^4 = 16 < 21$ (insufficient)
  - $p = 5 \\implies 2^5 = 32 \\ge 22$ (**Valid: $p = 5$ parity bits**, total 21-bit codeword).
- **Step 2 — Binary-to-Gray Gate Equations:**
  $$G_3 = B_3, \\quad G_2 = B_3 \\oplus B_2, \\quad G_1 = B_2 \\oplus B_1, \\quad G_0 = B_1 \\oplus B_0$$
- **Step 3 — Trace on $(B_3 B_2 B_1 B_0) = 1011$:**
  - $G_3 = 1$
  - $G_2 = 1 \\oplus 0 = 1$
  - $G_1 = 0 \\oplus 1 = 1$
  - $G_0 = 1 \\oplus 1 = 0$
  - **Result:** $(1110)_{{\\text{{Gray}}}}$.
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಸಂಖ್ಯಾ ಪದ್ಧತಿಗಳು ಮತ್ತು ಕೋಡ್‌ಗಳು",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (2's ಕಾಂಪ್ಲಿಮೆಂಟ್ ಮತ್ತು ಗ್ರೇ ಕೋಡ್)
$n$-ಬಿಟ್ 2's ಕಾಂಪ್ಲಿಮೆಂಟ್ ವ್ಯಾಪ್ತಿ $[-2^{{n-1}}, +2^{{n-1}}-1]$ ಏಕೆ ಅಸಮರೂಪವಾಗಿರುತ್ತದೆ ಮತ್ತು ಶಾಫ್ಟ್ ಎನ್‌ಕೋಡರ್‌ಗಳಲ್ಲಿ **Gray Code** ಏಕೆ ಬಳಸಲಾಗುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಏಕೈಕ ಶೂನ್ಯ (Unique Zero):** `0000` ದ 2's ಕಾಂಪ್ಲಿಮೆಂಟ್ ಪುನಃ `0000` ಆಗಿರುವುದರಿಂದ `-0` ಇರುವುದಿಲ್ಲ; ಹೆಚ್ಚುವರಿ `1000...0` ಸಂಕೇತವು $-2^{{n-1}}$ ಆಗುತ್ತದೆ.
- **ಹಂತ 2 — ಗ್ರೇ ಕೋಡ್:** ಅನುಕ್ರಮ ಸಂಖ್ಯೆಗಳು ಕೇವಲ **1 ಬಿಟ್** ಮಾತ್ರ ಬದಲಾಗುವುದರಿಂದ ಮೆಕ್ಯಾನಿಕಲ್ ಎನ್‌ಕೋಡರ್‌ಗಳಲ್ಲಿ ಮಲ್ಟಿ-ಬಿಟ್ ದೋಷಗಳು ತಪ್ಪುತ್ತವೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಮಸ್ಯೆ (ಹ್ಯಾಮಿಂಗ್ $(7,4)$ ದೋಷ ಪತ್ತೆ)
ಸಮ ಪ್ಯಾರಿಟಿ **Hamming $(7,4)$** ಕೋಡ್‌ವರ್ಡ್ **`1 0 1 0 0 0 1`** ($D_7 D_6 D_5 P_4 D_3 P_2 P_1$) ಸ್ವೀಕೃತವಾಗಿದ್ದರೆ ಸಿಂಡ್ರೋಮ್ ಬಿಟ್‌ಗಳು $(C_4, C_2, C_1)$ ಲೆಕ್ಕಹಾಕಿ ತಪ್ಪಾದ ಬಿಟ್ ಸರಿಪಡಿಸಿ.

{SOL_KN}
{SVG_NUM_HARD}
- **ಹಂತ 1 — ಸಿಂಡ್ರೋಮ್ ಲೆಕ್ಕಾಚಾರ:**
  - $C_1 = P_1 \\oplus D_3 \\oplus D_5 \\oplus D_7 = 1 \\oplus 0 \\oplus 1 \\oplus 1 = 1$
  - $C_2 = P_2 \\oplus D_3 \\oplus D_6 \\oplus D_7 = 0 \\oplus 0 \\oplus 0 \\oplus 1 = 1$
  - $C_4 = P_4 \\oplus D_5 \\oplus D_6 \\oplus D_7 = 0 \\oplus 1 \\oplus 0 \\oplus 1 = 0$
- **ಹಂತ 2 — ದೋಷದ ಸ್ಥಾನ:** $(011)_2 = 3 \\implies D_3$ ತಪ್ಪಾಗಿದೆ.
- **ಹಂತ 3 — ಸರಿಪಡಿಸಿದ ಕೋಡ್‌ವರ್ಡ್:** **`1 0 1 0 1 0 1`** (ಡೇಟಾ = `1011`).
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ ($m=16$ ಪ್ಯಾರಿಟಿ ಬಿಟ್‌ಗಳು ಮತ್ತು ಬೈನರಿ-ಗ್ರೇ ಪರಿವರ್ತನೆ)
16-ಬಿಟ್ ಡೇಟಾಗೆ $2^p \\ge m + p + 1$ ಪ್ರಕಾರ ಕನಿಷ್ಠ ಪ್ಯಾರಿಟಿ ಬಿಟ್‌ಗಳು $p$ ಕಂಡುಹಿಡಿಯಿರಿ ಮತ್ತು $(1011)_2$ ಅನ್ನು ಗ್ರೇ ಕೋಡ್‌ಗೆ XOR ಗೇಟ್ ಸಮೀಕರಣದಿಂದ ಪರಿವರ್ತಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಪ್ಯಾರಿಟಿ ಬಿಟ್‌ಗಳು:** $p = 5$ ಆದಾಗ $2^5 = 32 \\ge 16 + 5 + 1 = 22$ ಸತ್ಯವಾಗುತ್ತದೆ (ಒಟ್ಟು 21 ಬಿಟ್‌ಗಳು).
- **ಹಂತ 2 — ಗ್ರೇ ಕೋಡ್ $(1011)_2$:** $G_3 = 1, G_2 = 1\\oplus 0 = 1, G_1 = 0\\oplus 1 = 1, G_0 = 1\\oplus 1 = 0 \\implies (1110)_{{\\text{{Gray}}}}$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: संख्या प्रणाली और कोड",
            f"""### समस्या 1: वैचारिक चुनौती (2's कॉम्प्लीमेंट और ग्रे कोड)
$n$-बिट 2's कॉम्प्लीमेंट की सीमा $[-2^{{n-1}}, +2^{{n-1}}-1]$ क्यों होती है और रोटरी एनकोडर में बाइनरी के बजाय **Gray Code** क्यों उपयोग किया जाता है?

{SOL_HI}
- **चरण 1 — अद्वितीय शून्य:** `0000` का 2's कॉम्प्लीमेंट भी `0000` होता है, जिससे `-0` समाप्त होकर $-2^{{n-1}}$ का अतिरिक्त मान जुड़ता है।
- **चरण 2 — ग्रे कोड:** क्रमिक मान केवल **1 बिट** से बदलते हैं, जिससे सेंसर ट्रांजिशन गड़बड़ी रुकती है।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (हैमिंग $(7,4)$ सिंड्रोम त्रुटि सुधार)
सम समता (Even-Parity) **Hamming $(7,4)$** कोड **`1 0 1 0 0 0 1`** ($D_7 D_6 D_5 P_4 D_3 P_2 P_1$) प्राप्त हुआ है। सिंड्रोम $(C_4, C_2, C_1)$ निकालकर त्रुटि सुधारें।

{SOL_HI}
{SVG_NUM_HARD}
- **चरण 1 — सिंड्रोम गणना:**
  - $C_1 = P_1 \\oplus D_3 \\oplus D_5 \\oplus D_7 = 1 \\oplus 0 \\oplus 1 \\oplus 1 = 1$
  - $C_2 = P_2 \\oplus D_3 \\oplus D_6 \\oplus D_7 = 0 \\oplus 0 \\oplus 0 \\oplus 1 = 1$
  - $C_4 = P_4 \\oplus D_5 \\oplus D_6 \\oplus D_7 = 0 \\oplus 1 \\oplus 0 \\oplus 1 = 0$
- **चरण 2 — त्रुटि स्थान:** $(011)_2 = 3 \\implies D_3$ गलत है।
- **चरण 3 — सही कोडवर्ड:** **`1 0 1 0 1 0 1`** (डेटा = `1011`)।
{SOL_END}

---

### समस्या 3: डिज़ाइन ($m=16$ हैमिंग पैरिटी और बाइनरी-से-ग्रे रूपांतरण)
$m=16$ डेटा बिट्स के लिए $2^p \\ge m + p + 1$ से न्यूनतम पैरिटी बिट्स $p$ निकालें और $(1011)_2$ को XOR समीकरणों द्वारा ग्रे कोड में बदलें।

{SOL_HI}
- **चरण 1 — पैरिटी बिट्स:** $p = 4 \\implies 16 < 21$ (कम); $p = 5 \\implies 32 \\ge 22$ (मान्य, कुल 21 बिट्स)।
- **चरण 2 — ग्रे रूपांतरण:** $G_3 = 1, G_2 = 1\\oplus 0 = 1, G_1 = 0\\oplus 1 = 1, G_0 = 1\\oplus 1 = 0 \\implies (1110)_{{\\text{{Gray}}}}$।
{SOL_END}"""
        ),
    },

    "Boolean Algebra & Logic Simplification": {
        "title": "Challenge Practice Problem Set: Boolean Algebra & Logic Simplification",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಬೂಲಿಯನ್ ಬೀಜಗಣಿತ ಮತ್ತು K-Map",
        "title_hi": "चुनौती अभ्यास समस्या सेट: बूलियन बीजगणित और K-Map",
        "desc": "Hard-tier Quine-McCluskey Essential Prime Implicants, Static-1 hazard elimination, and 4-variable K-Map with don't-cares.",
        "desc_kn": "Essential Prime Implicants, Static-1 ಹಜಾರ್ಡ್ ನಿವಾರಣೆ ಮತ್ತು 4-ವೇರಿಯೇಬಲ್ K-Map Don't-Care ಸವಾಲುಗಳು.",
        "desc_hi": "एसेंशियल प्राइम इम्प्लिकेंट्स, स्टैटिक-1 हैजर्ड निवारण और 4-वेरिएबल K-Map की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Boolean Algebra & Logic Simplification",
            f"""### Problem 1: Conceptual Challenge (Static-1 Hazard & Essential Prime Implicants)
Explain why the minimal SOP expression $F(A,B,C) = A'C + AB$ suffers from a **Static-1 Hazard** during an input transition, and why adding a redundant consensus group in the K-Map eliminates it without changing the truth table.

{SOL_EN}
{SVG_BOOL_HARD}
- **Step 1 — Identifying the Transition Gap:** When $B = 1, C = 1$ and $A$ switches $1 \\to 0$:
  - Before switch ($A=1,B=1,C=1$): $AB = 1$ holds $F=1$.
  - After switch ($A=0,B=1,C=1$): $A'C = 1$ holds $F=1$.
  - Because NOT gate delay makes $A'$ rise slightly *after* $A$ falls, both product terms briefly drop to `0`, causing a $1 \\to 0 \\to 1$ glitch (**Static-1 Hazard**).
- **Step 2 — Consensus / Redundant Bridge Fix:** Applying Consensus Theorem $A'C + AB = A'C + AB + BC$ links the two adjacent K-Map pairs ($m_3, m_7$), holding $BC = 1$ solidly across the $A$ transition!
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (4-Variable K-Map with Don't-Cares)
Simplify the Boolean function using a 4-variable K-Map:
$$F(A,B,C,D) = \\Sigma m(1, 3, 7, 11, 15) + d(0, 2, 5)$$
Identify every **Essential Prime Implicant (EPI)** and find the minimal SOP expression.

{SOL_EN}
- **Step 1 — Place Minterms & Don't-Cares in Gray-Ordered Grid (`00, 01, 11, 10`):**
  - Row `AB=00`: $m_0(d), m_1(1), m_3(1), m_2(d)$
  - Row `AB=01`: $m_5(d), m_7(1)$
  - Row `AB=11`: $m_{{15}}(1)$
  - Row `AB=10`: $m_{{11}}(1)$
- **Step 2 — Form Maximal $2^k$ Implicants:**
  - **Quad 1 (Column `CD=11`: $m_3, m_7, m_{{15}}, m_{{11}}$):** Eliminates $A, B \\implies C D$. Essential because $m_{{11}}$ and $m_{{15}}$ are covered by no other group.
  - **Quad 2 (Row `AB=00`: $m_0(d), m_1(1), m_3(1), m_2(d)$) OR Quad (`m_1, m_3, m_5(d), m_7`):**
    - Using Row `AB=00` gives $A'B'$ (covers $m_1, m_3$).
    - Or using $m_1, m_3, m_5(d), m_7$ gives $A'D$ (also covers $m_1, m_3, m_7$).
- **Step 3 — Minimal SOP:** $F(A,B,C,D) = CD + A'D$ (or equivalently $CD + A'B'$). Notice total boolean functions of $n=4$ variables is $2^{{2^4}} = 65536$.
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Algebraic Proof + 2-Level Minimal Implementation)
Using De Morgan's Laws and Boolean identities (without a truth table), prove and minimize:
$$F = ((AB)' \\cdot A)' + (B + A'B')'$$
Then verify with the symmetric quad $G(A,B,C,D) = \\Sigma m(0,2,5,7,8,10,13,15) = B'D' + BD$.

{SOL_EN}
- **Step 1 — Apply De Morgan's Laws to First Term:**
  $$((AB)' \\cdot A)' = (AB)'' + A' = AB + A'$$
  By Absorption ($A' + AB = A' + B$): First term simplifies to $A' + B$.
- **Step 2 — Simplify Second Term:**
  $$B + A'B' = B + A' \\quad \\text{{(Absorption)}}$$
  Invert: $(B + A')' = B'A = AB'$.
- **Step 3 — Combine Both Terms:**
  $$F = (A' + B) + AB' = A' + (B + AB') = A' + B + A = 1$$
  Wait: check $A' + A = 1 \\implies 1 + B = 1$! The entire circuit simplifies to constant **Logic HIGH (`1`)** — zero gates needed!
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಬೂಲಿಯನ್ ಬೀಜಗಣಿತ ಮತ್ತು K-Map",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Static-1 Hazard ಮತ್ತು Redundant Group)
$F(A,B,C) = A'C + AB$ ಕನಿಷ್ಠ SOP ಅಭಿವ್ಯಕ್ತಿಯಲ್ಲಿ **Static-1 Hazard** ಏಕೆ ಉಂಟಾಗುತ್ತದೆ ಮತ್ತು K-Map ನಲ್ಲಿ ಹೆಚ್ಚುವರಿ $BC$ ಗುಂಪು ಸೇರಿಸುವುದರಿಂದ ಅದು ಹೇಗೆ ನಿವಾರಣೆಯಾಗುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
{SVG_BOOL_HARD}
- **ಹಂತ 1 — ವಿಳಂಬ ದೋಷ:** $B=1, C=1$ ಇದ್ದು $A: 1 \\to 0$ ಬದಲಾದಾಗ, NOT ಗೇಟ್ ವಿಳಂಬದಿಂದಾಗಿ $AB$ ಸೊನ್ನೆಯಾದ ತಕ್ಷಣ $A'C$ ಏಳುವುದಿಲ್ಲ; ಕ್ಷಣಕಾಲ $F=0$ ಆಗಿ ಗ್ಲಿಚ್ ಉಂಟಾಗುತ್ತದೆ.
- **ಹಂತ 2 — ಪರಿಹಾರ:** Consensus ಪದ $BC$ ಅನ್ನು ಸೇರಿಸಿದರೆ ($A'C + AB + BC$), $B=C=1$ ಅವಧಿಯಲ್ಲಿ ಔಟ್‌ಪುಟ್ ನಿರಂತರ `1` ಆಗಿರುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಮಸ್ಯೆ (Don't-Care ಸಹಿತ 4-ವೇರಿಯೇಬಲ್ K-Map)
$$F(A,B,C,D) = \\Sigma m(1, 3, 7, 11, 15) + d(0, 2, 5)$$
ಅನ್ನು K-Map ಬಳಸಿ ಕನಿಷ್ಠ SOP ರೂಪಕ್ಕೆ ಸಂಕ್ಷಿಪ್ತಗೊಳಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — Quad 1 (`CD=11`: $m_3, m_7, m_{{15}}, m_{{11}}$):** $CD$ ಪದವನ್ನು ನೀಡುತ್ತದೆ (ಅಗತ್ಯ EPI).
- **ಹಂತ 2 — Quad 2 ($m_1, m_3, m_5(d), m_7$):** $A'D$ ಪದವನ್ನು ನೀಡುತ್ತದೆ (ಅಥವಾ Row `00` ನಿಂದ $A'B'$).
- **ಅಂತಿಮ ಉತ್ತರ:** $F = CD + A'D$ (ಅಥವಾ $CD + A'B'$).
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ಬೀಜಗಣಿತ ಸಾಧನೆ
ಡಿ ಮೋರ್ಗನ್ ನಿಯಮಗಳಿಂದ ಸಂಕ್ಷಿಪ್ತಗೊಳಿಸಿ: $F = ((AB)' \\cdot A)' + (B + A'B')'$.

{SOL_KN}
- **ಹಂತ 1:** $((AB)' \\cdot A)' = AB + A' = A' + B$.
- **ಹಂತ 2:** $(B + A'B')' = (B + A')' = AB'$.
- **ಹಂತ 3:** $F = A' + B + AB' = A' + B + A = 1$ (ಸ್ಥಿರ ತರ್ಕ `1`).
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: बूलियन बीजगणित और K-Map",
            f"""### समस्या 1: वैचारिक चुनौती (Static-1 हैजर्ड और रिडंडेंट ग्रुप)
समझाएं कि न्यूनतम SOP व्यंजक $F(A,B,C) = A'C + AB$ में **Static-1 Hazard** क्यों होता है और K-Map में अतिरिक्त $BC$ समूह जोड़कर इसे कैसे दूर किया जाता है।

{SOL_HI}
{SVG_BOOL_HARD}
- **चरण 1 — ट्रांजिशन गैप:** जब $B=1, C=1$ हो और $A$, $1 \\to 0$ बदले, तो NOT गेट के विलंब के कारण कुछ नैनोसेकंड के लिए दोनों पद 0 हो जाते हैं ($1 \\to 0 \\to 1$ ग्लिच)।
- **चरण 2 — कंसेंसस समाधान:** अतिरिक्त पद $BC$ जोड़ने पर ($A'C + AB + BC$) $A$ के बदलने पर भी आउटपुट लगातार `1` बना रहता है।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (Don't-Care के साथ 4-वेरिएबल K-Map)
$$F(A,B,C,D) = \\Sigma m(1, 3, 7, 11, 15) + d(0, 2, 5)$$
को K-Map द्वारा न्यूनतम SOP रूप में सरल करें।

{SOL_HI}
- **चरण 1 — Quad 1 (`CD=11`: $m_3, m_7, m_{{15}}, m_{{11}}$):** यह आवश्यक प्राइम इम्प्लिकेंट $CD$ देता है।
- **चरण 2 — Quad 2 ($m_1, m_3, m_5(d), m_7$):** यह $A'D$ देता है (या पंक्ति `00` से $A'B'$).
- **न्यूनतम SOP:** $F = CD + A'D$ (या $CD + A'B'$)।
{SOL_END}

---

### समस्या 3: बीजगणितीय सरलीकरण
डी मॉर्गन के नियमों से सिद्ध करें: $F = ((AB)' \\cdot A)' + (B + A'B')'$।

{SOL_HI}
- **चरण 1:** $((AB)' \\cdot A)' = AB + A' = A' + B$।
- **चरण 2:** $(B + A'B')' = (B + A')' = AB'$।
- **चरण 3:** $F = A' + B + AB' = A' + B + A = 1$ (सदैव लॉजिक `1`)।
{SOL_END}"""
        ),
    },

    "Logic Gates & Universal Realization": {
        "title": "Challenge Practice Problem Set: Logic Gates & Universal Realization",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಲಾಜಿಕ್ ಗೇಟ್‌ಗಳು ಮತ್ತು ಯುನಿವರ್ಸಲ್ ಸಾಕ್ಷಾತ್ಕಾರ",
        "title_hi": "चुनौती अभ्यास समस्या सेट: लॉजिक गेट्स और यूनिवर्सल रियलाइजेशन",
        "desc": "Hard-tier positive/negative logic duality, multi-input XOR/XNOR parity chains, and minimum NAND/NOR gate optimization.",
        "desc_kn": "ಧನಾತ್ಮಕ/ಋಣಾತ್ಮಕ ಲಾಜಿಕ್ ದ್ವಂದ್ವತೆ, ಪ್ಯಾರಿಟಿ ಚೈನ್‌ಗಳು ಮತ್ತು ಕನಿಷ್ಠ NAND/NOR ಗೇಟ್ ವಿನ್ಯಾಸ ಸವಾಲುಗಳು.",
        "desc_hi": "पॉजिटिव/नेगेटिव लॉजिक डुएलिटी, पैरिटी चेन और न्यूनतम NAND/NOR गेट डिज़ाइन की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Logic Gates & Universal Realization",
            f"""### Problem 1: Conceptual Challenge (Positive vs Negative Logic & Multi-Input XNOR)
Prove why a **Positive-Logic AND gate** functions identically as a **Negative-Logic OR gate**, and determine whether a **3-input XNOR** gate equals a **3-input XOR** gate or its complement.

{SOL_EN}
- **Step 1 — Positive vs Negative Logic Duality:** Under positive logic, $+5\\text{{V}} = 1, 0\\text{{V}} = 0$: output is $+5\\text{{V}}$ only when both inputs are $+5\\text{{V}}$. Under negative logic ($0\\text{{V}} = 1, +5\\text{{V}} = 0$), output becomes logical `1` ($0\\text{{V}}$) whenever *either* input is logical `1` ($0\\text{{V}}$) — exact **Negative-Logic OR** behavior!
- **Step 2 — 3-Input XOR vs XNOR Trap:**
  - $A \\oplus B \\oplus C = 1$ for odd number of `1`s: $\\Sigma m(1, 2, 4, 7)$.
  - Complementing for 3-input XNOR gives $\\overline{{(A \\oplus B)}} \\oplus C = ((A \\oplus B)' \\oplus C) = \\Sigma m(1, 2, 4, 7)$!
  - Thus for an **odd number of inputs** (e.g., 3 inputs), cascaded `XNOR` equals `XOR`; for an **even number of inputs** (2, 4), `XNOR` is the complement of `XOR`.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (SOP-to-NAND Gate Count & 4-Bit Even Parity)
A 4-bit data word $A_3 A_2 A_1 A_0 = 1011$ enters an **even-parity generator** $P = A_3 \\oplus A_2 \\oplus A_1 \\oplus A_0$. Compute $P$, and find the minimum number of 2-input **NAND** vs **NOR** gates required to build $Y = A \\oplus B$ from scratch.

{SOL_EN}
- **Step 1 — Even Parity Computation:**
  $$P = 1 \\oplus 0 \\oplus 1 \\oplus 1 = (1 \\oplus 0) \\oplus (1 \\oplus 1) = 1 \\oplus 0 = 1$$
  Total `1`s in transmitted 5-bit frame `(1011, 1)` = 4 (even!).
- **Step 2 — Universal Gate Counts for XOR ($A'B + AB'$):**
  - **Minimum NAND gates = 4** (using shared term $(AB)'$):
    - $G_1 = (AB)'$, $G_2 = (A \\cdot G_1)'$, $G_3 = (B \\cdot G_1)'$, $G_4 = (G_2 \\cdot G_3)' = A \\oplus B$.
  - **Minimum NOR gates = 5** (5 gates needed for XOR, whereas 4 NOR gates realize XNOR).
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (4-NAND XOR & Optimal NAND Realization of SOP)
Draw and derive the minimal 2-input **NAND-only** realization of $Y = A \\oplus B$ using exactly **4 gates** (explicitly proving each gate output algebraically with De Morgan's Law).

{SOL_EN}
{SVG_GATE_MEDIUM}
- **Step 1 — Gate-by-Gate Algebraic Derivation:**
  - Gate 1: $T_1 = (A \\cdot B)'$
  - Gate 2: $T_2 = (A \\cdot T_1)' = (A(A' + B'))' = (AB')' = A' + B$
  - Gate 3: $T_3 = (B \\cdot T_1)' = (B(A' + B'))' = (A'B)' = A + B'$
  - Gate 4: $Y = (T_2 \\cdot T_3)' = ((AB')' \\cdot (A'B)')' = AB' + A'B = A \\oplus B$ (via De Morgan!).
- **Step 2 — Gate Saving:** Compared to direct AND-OR-NOT conversion ($3 + 2 = 5$ NAND gates), sharing $T_1 = (AB)'$ saves 1 gate and equalizes propagation paths to 3 gate delays.
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಲಾಜಿಕ್ ಗೇಟ್‌ಗಳು ಮತ್ತು ಯುನಿವರ್ಸಲ್ ಸಾಕ್ಷಾತ್ಕಾರ",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Positive/Negative Logic ಮತ್ತು 3-Input XNOR)
ಧನಾತ್ಮಕ ಲಾಜಿಕ್ AND ಗೇಟ್ ಋಣಾತ್ಮಕ ಲಾಜಿಕ್ OR ಗೇಟ್‌ನಂತೆ ಹೇಗೆ ವರ್ತಿಸುತ್ತದೆ ಮತ್ತು 3-ಇನ್‌ಪುಟ್ XNOR ಹಾಗೂ 3-ಇನ್‌ಪುಟ್ XOR ಏಕೆ ಸಮಾನವಾಗಿರುತ್ತವೆ ಎಂಬುದನ್ನು ಸಾಧಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಲಾಜಿಕ್ ದ್ವಂದ್ವತೆ:** ಧನಾತ್ಮಕ ಲಾಜಿಕ್‌ನಲ್ಲಿ $+5\\text{{V}}=1$; ಋಣಾತ್ಮಕ ಲಾಜಿಕ್‌ನಲ್ಲಿ $0\\text{{V}}=1$. ಯಾವುದೇ ಇನ್‌ಪುಟ್ $0\\text{{V}}$ ಇದ್ದರೆ ಔಟ್‌ಪುಟ್ $0\\text{{V}}$ (`1`) ಆಗುವುದರಿಂದ Positive AND = Negative OR ಆಗುತ್ತದೆ.
- **ಹಂತ 2 — ಬೆಸ ಇನ್‌ಪುಟ್ ನಿಯಮ:** 3 ಇನ್‌ಪುಟ್‌ಗಳಂತಹ ಬೆಸ ಸಂಖ್ಯೆಯ ಇನ್‌ಪುಟ್‌ಗಳಿಗೆ 3-input XNOR ಮತ್ತು 3-input XOR ಸಮಾನ ಸತ್ಯ ಕೋಷ್ಟಕ ($\\Sigma m(1,2,4,7)$) ನೀಡುತ್ತವೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ಸಂಖ್ಯಾತ್ಮಕ ವಿಶ್ಲೇಷಣೆ (Even Parity ಮತ್ತು ಕನಿಷ್ಠ NAND/NOR)
$A_3 A_2 A_1 A_0 = 1011$ ಗೆ ಸಮ ಪ್ಯಾರಿಟಿ ಬಿಟ್ $P$ ಲೆಕ್ಕಹಾಕಿ ಹಾಗೂ $A \\oplus B$ ರಚಿಸಲು ಬೇಕಾದ ಕನಿಷ್ಠ 2-ಇನ್‌ಪುಟ್ NAND ಮತ್ತು NOR ಗೇಟ್‌ಗಳ ಸಂಖ್ಯೆಯನ್ನು ತಿಳಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — ಸಮ ಪ್ಯಾರಿಟಿ:** $P = 1 \\oplus 0 \\oplus 1 \\oplus 1 = 1$ (ಒಟ್ಟು ನಾಲ್ಕು `1` ಗಳು — ಸಮ!).
- **ಹಂತ 2 — ಕನಿಷ್ಠ ಗೇಟ್‌ಗಳು:** XOR ಗಾಗಿ ಕನಿಷ್ಠ **4 NAND ಗೇಟ್‌ಗಳು** ಅಥವಾ **5 NOR ಗೇಟ್‌ಗಳು** ಬೇಕು.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ (4-NAND ಗೇಟ್ XOR ಸಾಕ್ಷಾತ್ಕಾರ)
ಕೇವಲ **4 NAND ಗೇಟ್‌ಗಳನ್ನು** ಬಳಸಿ $Y = A \\oplus B$ ವಿನ್ಯಾಸಗೊಳಿಸಿ ಮತ್ತು ಡಿ ಮೋರ್ಗನ್ ನಿಯಮದಿಂದ ಸಾಧಿಸಿ.

{SOL_KN}
{SVG_GATE_MEDIUM}
- **ಹಂತ 1:** $T_1 = (AB)'$, $T_2 = (A \\cdot T_1)' = (AB')'$, $T_3 = (B \\cdot T_1)' = (A'B)'$.
- **ಹಂತ 2:** $Y = (T_2 \\cdot T_3)' = AB' + A'B = A \\oplus B$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: लॉजिक गेट्स और यूनिवर्सल रियलाइजेशन",
            f"""### समस्या 1: वैचारिक चुनौती (पॉजिटिव/नेगेटिव लॉजिक और 3-इनपुट XNOR)
सिद्ध करें कि पॉजिटिव-लॉजिक AND गेट नेगेटिव-लॉजिक OR गेट जैसा कार्य क्यों करता है, तथा 3-इनपुट XNOR और 3-इनपुट XOR समतुल्य क्यों होते हैं?

{SOL_HI}
- **चरण 1 — डुएलिटी:** नेगेटिव लॉजिक ($0\\text{{V}}=1, +5\\text{{V}}=0$) में किसी भी इनपुट के $0\\text{{V}}$ (`1`) होने पर आउटपुट $0\\text{{V}}$ (`1`) मिलता है — यानी Positive AND = Negative OR।
- **चरण 2 — विषम इनपुट नियम:** विषम इनपुट (3 इनपुट) के लिए कैस्केडेड XNOR और XOR दोनों $\\Sigma m(1,2,4,7)$ देते हैं।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (Even Parity और न्यूनतम NAND/NOR संख्या)
$A_3 A_2 A_1 A_0 = 1011$ के लिए सम पैरिटी बिट $P$ निकालें तथा $A \\oplus B$ के लिए न्यूनतम 2-इनपुट NAND व NOR गेट की संख्या बताएं।

{SOL_HI}
- **चरण 1 — सम पैरिटी:** $P = 1 \\oplus 0 \\oplus 1 \\oplus 1 = 1$ (कुल चार `1` — सम!)।
- **चरण 2 — गेट संख्या:** XOR के लिए न्यूनतम **4 NAND गेट** या **5 NOR गेट** आवश्यक हैं।
{SOL_END}

---

### समस्या 3: डिज़ाइन (4-NAND गेट XOR सर्किट)
ठीक **4 NAND गेट** का उपयोग कर $Y = A \\oplus B$ डिजाइन करें और डी मॉर्गन नियम से सिद्ध करें।

{SOL_HI}
{SVG_GATE_MEDIUM}
- **चरण 1:** $T_1 = (AB)'$, $T_2 = (A \\cdot T_1)' = (AB')'$, $T_3 = (B \\cdot T_1)' = (A'B)'$।
- **चरण 2:** $Y = (T_2 \\cdot T_3)' = AB' + A'B = A \\oplus B$।
{SOL_END}"""
        ),
    },

    "Combinational Logic Circuits": {
        "title": "Challenge Practice Problem Set: Combinational Logic Circuits",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಕಾಂಬಿನೇಷನಲ್ ಲಾಜಿಕ್ ಸರ್ಕ್ಯೂಟ್‌ಗಳು",
        "title_hi": "चुनौती अभ्यास समस्या सेट: कॉम्बिनेशनल लॉजिक सर्किट्स",
        "desc": "Hard-tier Carry Look-Ahead Adder delay reduction, 4:1 MUX 3-variable function synthesis, and Full Adder decomposition.",
        "desc_kn": "ಕ್ಯಾರಿ ಲುಕ್-ಅಹೆಡ್ ಆಡರ್, 4:1 MUX ನಿಂದ 3-ವೇರಿಯೇಬಲ್ ಫಂಕ್ಷನ್ ವಿನ್ಯಾಸ ಮತ್ತು ಫುಲ್ ಆಡರ್ ಸವಾಲುಗಳು.",
        "desc_hi": "कैरी लुक-अहेड एडर (CLA), 4:1 MUX से 3-वेरिएबल लॉजिक और फुल एडर डिज़ाइन की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Combinational Logic Circuits",
            f"""### Problem 1: Conceptual Challenge (Ripple-Carry vs Carry Look-Ahead Adder)
Explain why an $n$-bit **Ripple-Carry Adder (RCA)** has $O(n)$ carry delay while a **Carry Look-Ahead Adder (CLA)** compresses carry generation to $O(1)$ two-level logic depth using Propagate ($P_i$) and Generate ($G_i$) signals.

{SOL_EN}
- **Step 1 — RCA Bottleneck:** Stage $i$ cannot settle $C_{{i+1}}$ until $C_i$ ripples sequentially from bit `0` through $n$ full-adder carry chains ($2n$ gate delays).
- **Step 2 — CLA Parallel Equations:** Defining $G_i = A_i B_i$ and $P_i = A_i \\oplus B_i$:
  $$C_1 = G_0 + P_0 C_0$$
  $$C_2 = G_1 + P_1 G_0 + P_1 P_0 C_0$$
  $$C_3 = G_2 + P_2 G_1 + P_2 P_1 G_0 + P_2 P_1 P_0 C_0$$
- **Step 3 — Constant Gate Delay:** Every $C_i$ is expressed directly from primary inputs $(A, B, C_0)$ in an AND-OR Sum-of-Products network (only ~3 gate delays total for 4 bits!).
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (CLA Stage Evaluation + MUX Sizing)
Given 4-bit CLA inputs $A = 1011_2$, $B = 0101_2$, and $C_0 = 1$, evaluate $(G_i, P_i)$ for $i = 0, 1, 2$ and compute $C_3$. Also calculate the minimum **4-to-1 MUXes** needed to build a **16-to-1 MUX**.

{SOL_EN}
- **Step 1 — Bitwise $G_i = A_i B_i$ and $P_i = A_i \\oplus B_i$ (LSB $i=0$):**
  - $i=0$: $A_0=1, B_0=1 \\implies G_0 = 1, P_0 = 0$
  - $i=1$: $A_1=1, B_1=0 \\implies G_1 = 0, P_1 = 1$
  - $i=2$: $A_2=0, B_2=1 \\implies G_2 = 0, P_2 = 1$
- **Step 2 — Evaluate $C_1, C_2, C_3$:**
  - $C_1 = G_0 + P_0 C_0 = 1 + 0(1) = 1$
  - $C_2 = G_1 + P_1 C_1 = 0 + 1(1) = 1$
  - $C_3 = G_2 + P_2 C_2 = 0 + 1(1) = 1$
- **Step 3 — 16:1 MUX from 4:1 MUXes:** First stage = $16 / 4 = 4$ MUXes (select $S_1 S_0$); second stage = $4 / 4 = 1$ MUX (select $S_3 S_2$) $\\implies$ **5 total 4-to-1 MUXes**.
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Realize 3-Var $F(A,B,C)$ via 4:1 MUX + Full Adder from HAs)
Implement $F(A, B, C) = \\Sigma m(1, 3, 5, 6)$ using a single **4-to-1 MUX** with select lines $S_1 = A, S_0 = B$, and verify the **1-bit Full Adder** construction from Half Adders.

{SOL_EN}
{SVG_COMB_EASY}
- **Step 1 — Implementation Table (Select $A, B$; Data input expressed in $C$):**
  - $AB = 00$ ($m_0=0, m_1=1$) $\\implies I_0 = C$
  - $AB = 01$ ($m_2=0, m_3=1$) $\\implies I_1 = C$
  - $AB = 10$ ($m_4=0, m_5=1$) $\\implies I_2 = C$
  - $AB = 11$ ($m_6=1, m_7=0$) $\\implies I_3 = C'$
- **Step 2 — Wiring Summary:** Connect $(I_0, I_1, I_2, I_3) = (C, C, C, C')$ with $S_1=A, S_0=B$.
- **Step 3 — Full Adder from 2 HAs + 1 OR:** HA1 gives $S_1 = A\\oplus B, C_1 = AB$; HA2 takes $(S_1, C_{{in}})$ giving $S = A\\oplus B\\oplus C_{{in}}, C_2 = C_{{in}}(A\\oplus B)$; final OR gives $C_{{out}} = C_1 + C_2 = AB + C_{{in}}(A\\oplus B)$.
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಕಾಂಬಿನೇಷನಲ್ ಲಾಜಿಕ್ ಸರ್ಕ್ಯೂಟ್‌ಗಳು",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Ripple-Carry vs Carry Look-Ahead Adder)
Ripple-Carry Adder ನ $O(n)$ ವಿಳಂಬವನ್ನು Carry Look-Ahead Adder ($P_i, G_i$) ಹೇಗೆ ಸ್ಥಿರ $O(1)$ ಮಟ್ಟಕ್ಕೆ ತಗ್ಗಿಸುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — RCA ಮಿತಿ:** ಪ್ರತಿ ಹಂತವೂ ಹಿಂದಿನ ಕ್ಯಾರಿ $C_i$ ಬರುವವರೆಗೆ ಕಾಯಬೇಕಾಗುತ್ತದೆ.
- **ಹಂತ 2 — CLA ಸಮೀಕರಣಗಳು:** $G_i = A_i B_i, P_i = A_i \\oplus B_i$ ಬಳಸಿ $C_3 = G_2 + P_2 G_1 + P_2 P_1 G_0 + P_2 P_1 P_0 C_0$ ಅನ್ನು ಒಂದೇ ಹಂತದಲ್ಲಿ ಲೆಕ್ಕಹಾಕಲಾಗುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ಸಂಖ್ಯಾತ್ಮಕ ವಿಶ್ಲೇಷಣೆ (CLA ಕ್ಯಾರಿ ಮತ್ತು 16:1 MUX)
$A = 1011_2, B = 0101_2, C_0 = 1$ ಗಾಗಿ $C_3$ ಕಂಡುಹಿಡಿಯಿರಿ ಮತ್ತು **16:1 MUX** ರಚಿಸಲು ಎಷ್ಟು **4:1 MUX** ಗಳು ಬೇಕು ಎಂದು ಲೆಕ್ಕಹಾಕಿ.

{SOL_KN}
- **ಹಂತ 1:** $G_0=1, P_0=0 \\implies C_1=1$; $G_1=0, P_1=1 \\implies C_2=1$; $G_2=0, P_2=1 \\implies C_3=1$.
- **ಹಂತ 2 — 16:1 MUX:** $4 + 1 = \\mathbf{{5}}$ **4:1 MUX** ಗಳು.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ ($4:1$ MUX ಮೂಲಕ $F(A,B,C)=\\Sigma m(1,3,5,6)$)
$S_1=A, S_0=B$ ಆಯ್ಕೆ ರೇಖೆಗಳೊಂದಿಗೆ 4:1 MUX ಬಳಸಿ $F = \\Sigma m(1,3,5,6)$ ವಿನ್ಯಾಸಗೊಳಿಸಿ.

{SOL_KN}
{SVG_COMB_EASY}
- **ಹಂತ 1 — ಇನ್‌ಪುಟ್‌ಗಳು:** $AB=00 \\to I_0=C$, $AB=01 \\to I_1=C$, $AB=10 \\to I_2=C$, $AB=11 \\to I_3=C'$.
- **ಹಂತ 2 — ಫುಲ್ ಆಡರ್:** 2 Half Adders + 1 OR gate ಮೂಲಕ $S = A\\oplus B\\oplus C_{{in}}$ ಮತ್ತು $C_{{out}} = AB + C_{{in}}(A\\oplus B)$ ಸಾಧಿತವಾಗುತ್ತದೆ.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: कॉम्बिनेशनल लॉजिक सर्किट्स",
            f"""### समस्या 1: वैचारिक चुनौती (Ripple-Carry बनाम Carry Look-Ahead Adder)
Ripple-Carry Adder की $O(n)$ देरी को Carry Look-Ahead Adder ($P_i, G_i$) किस प्रकार $O(1)$ समान्तर स्तर तक कम करता है?

{SOL_HI}
- **चरण 1 — RCA सीमा:** प्रत्येक चरण पिछले कैरी $C_i$ की प्रतीक्षा करता है ($2n$ गेट विलंब)।
- **चरण 2 — CLA समीकरण:** $G_i = A_i B_i, P_i = A_i \\oplus B_i$ से $C_3 = G_2 + P_2 G_1 + P_2 P_1 G_0 + P_2 P_1 P_0 C_0$ सीधे प्राथमिक इनपुट से प्राप्त होता है।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (CLA कैरी एवं 16:1 MUX)
$A = 1011_2, B = 0101_2, C_0 = 1$ के लिए $C_3$ निकालें और **16:1 MUX** बनाने के लिए न्यूनतम **4:1 MUX** की संख्या ज्ञात करें।

{SOL_HI}
- **चरण 1:** $G_0=1, P_0=0 \\implies C_1=1$; $G_1=0, P_1=1 \\implies C_2=1$; $G_2=0, P_2=1 \\implies C_3=1$।
- **चरण 2 — 16:1 MUX:** $4 + 1 = \\mathbf{{5}}$ **4:1 MUX**।
{SOL_END}

---

### समस्या 3: डिज़ाइन ($4:1$ MUX से $F(A,B,C)=\\Sigma m(1,3,5,6)$)
चयन लाइनों $S_1=A, S_0=B$ के साथ 4:1 MUX द्वारा $F = \\Sigma m(1,3,5,6)$ कार्यान्वित करें।

{SOL_HI}
{SVG_COMB_EASY}
- **चरण 1 — इनपुट मैपिंग:** $I_0 = C, I_1 = C, I_2 = C, I_3 = C'$।
- **चरण 2 — फुल एडर:** 2 Half Adders + 1 OR gate से $S = A\\oplus B\\oplus C_{{in}}$ और $C_{{out}} = AB + C_{{in}}(A\\oplus B)$ बनता है।
{SOL_END}"""
        ),
    },
}


CHALLENGE_PRACTICE_SETS.update({
    # =========================================================================
    # SUBJECT 3: ENGINEERING MATHEMATICS
    # =========================================================================
    "Matrices & Linear Systems": {
        "title": "Challenge Practice Problem Set: Matrices & Linear Systems",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಮತ್ತು ರೇಖೀಯ ವ್ಯವಸ್ಥೆಗಳು",
        "title_hi": "चुनौती अभ्यास समस्या सेट: आव्यूह और रैखिक निकाय",
        "desc": "Hard-tier Rouché–Capelli rank consistency, Cayley-Hamilton inverse & power synthesis, and modal diagonalization.",
        "desc_kn": "ರೌಚೆ-ಕ್ಯಾಪೆಲ್ಲಿ ಸ್ಥಿರತೆ, ಕೇಲಿ-ಹ್ಯಾಮಿಲ್ಟನ್ ವಿಲೋಮ ಮತ್ತು ಡಯಾಗೊನಲೈಜೇಶನ್ ಸವಾಲುಗಳು.",
        "desc_hi": "राउशे-कैपेली संगति, केली-हैमिल्टन प्रमेय और विकर्णीकरण (Diagonalization) की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Matrices & Linear Systems",
            f"""### Problem 1: Conceptual Challenge (Rouché–Capelli Theorem & Geometric Multiplicity)
State the exact rank conditions under which a $3 \\times 3$ system $AX = B$ has **unique**, **infinitely many**, or **no** solutions, and explain when a real square matrix $A$ with repeated eigenvalues fails to be diagonalizable ($P^{{-1}}AP = D$).

{SOL_EN}
- **Step 1 — Rouché–Capelli Consistency:** Let $r_A = \\text{{Rank}}(A)$ and $r_{{AB}} = \\text{{Rank}}([A|B])$ for $n = 3$ unknowns:
  - **Inconsistent (No Solution):** $r_A \\neq r_{{AB}}$ (at least one row simplifies to $[0\\;0\\;0 \\mid c \\neq 0]$).
  - **Consistent Unique Solution:** $r_A = r_{{AB}} = 3$ ($\\det(A) \\neq 0$).
  - **Consistent Infinite Solutions:** $r_A = r_{{AB}} = r < 3$, yielding $3 - r$ free parameters.
- **Step 2 — Diagonalizability Failure:** Matrix $A_{{n \\times n}}$ is diagonalizable if and only if it possesses $n$ **linearly independent eigenvectors**. When an eigenvalue $\\lambda$ has algebraic multiplicity $> 1$ (e.g., $\\begin{{pmatrix}} 2 & 1 \\\\ 0 & 2 \\end{{pmatrix}}$) but geometric multiplicity $n - \\text{{Rank}}(A - \\lambda I)$ is strictly smaller, $P$ becomes singular and cannot invert.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Cayley-Hamilton $A^{{-1}}$ & $A^3$)
Verify the Cayley-Hamilton theorem for $A = \\begin{{pmatrix}} 4 & 1 \\\\ 2 & 3 \\end{{pmatrix}}$, and use its characteristic matrix polynomial directly to compute $A^{{-1}}$ and $A^3$.

{SOL_EN}
- **Step 1 — Characteristic Equation:**
  - $\\text{{tr}}(A) = 4 + 3 = 7$, $\\det(A) = (4)(3) - (1)(2) = 10$.
  - $\\lambda^2 - 7\\lambda + 10 = 0 \\implies$ Eigenvalues $\\lambda_1 = 5,\\; \\lambda_2 = 2$.
- **Step 2 — Verify Cayley-Hamilton ($A^2 - 7A + 10I = 0$):**
  $$A^2 = \\begin{{pmatrix}} 18 & 7 \\\\ 14 & 11 \\end{{pmatrix}}, \\quad 7A = \\begin{{pmatrix}} 28 & 7 \\\\ 14 & 21 \\end{{pmatrix}}, \\quad 10I = \\begin{{pmatrix}} 10 & 0 \\\\ 0 & 10 \\end{{pmatrix}}$$
  $$A^2 - 7A + 10I = \\begin{{pmatrix}} 18-28+10 & 7-7+0 \\\\ 14-14+0 & 11-21+10 \\end{{pmatrix}} = \\begin{{pmatrix}} 0 & 0 \\\\ 0 & 0 \\end{{pmatrix}}$$
- **Step 3 — Compute $A^{{-1}}$:** Multiply by $A^{{-1}}$: $A - 7I + 10A^{{-1}} = 0 \\implies A^{{-1}} = \\frac{{1}}{{10}}(7I - A)$:
  $$A^{{-1}} = \\frac{{1}}{{10}} \\begin{{pmatrix}} 3 & -1 \\\\ -2 & 4 \\end{{pmatrix}}$$
- **Step 4 — Compute $A^3$:** $A^3 = A(7A - 10I) = 7A^2 - 10A = 7(7A - 10I) - 10A = 39A - 70I$:
  $$A^3 = \\begin{{pmatrix}} 156 - 70 & 39 \\\\ 78 & 117 - 70 \\end{{pmatrix}} = \\begin{{pmatrix}} 86 & 39 \\\\ 78 & 47 \\end{{pmatrix}}$$
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Consistency Parameter Tuning & Orthogonal Diagonalization)
Find all values of $k$ for which the system below has **infinitely many solutions** vs **no solution**:
$$x + y + z = 6, \\qquad x + 2y + 3z = 10, \\qquad x + 2y + kz = m$$
Then explicitly find the parameter-dependent general solution when $k = 3, m = 10$.

{SOL_EN}
- **Step 1 — Row-Reduce Augmented Matrix $[A|B]$:**
  $$\\left[\\begin{{array}}{{ccc|c}} 1 & 1 & 1 & 6 \\\\ 1 & 2 & 3 & 10 \\\\ 1 & 2 & k & m \\end{{array}}\\right] \\xrightarrow{{R_2-R_1,\\; R_3-R_1}} \\left[\\begin{{array}}{{ccc|c}} 1 & 1 & 1 & 6 \\\\ 0 & 1 & 2 & 4 \\\\ 0 & 1 & k-1 & m-6 \\end{{array}}\\right] \\xrightarrow{{R_3-R_2}} \\left[\\begin{{array}}{{ccc|c}} 1 & 1 & 1 & 6 \\\\ 0 & 1 & 2 & 4 \\\\ 0 & 0 & k-3 & m-10 \\end{{array}}\\right]$$
- **Step 2 — Classify Solution Regimes:**
  - **Unique Solution:** $k \\neq 3$ (Rank = 3 regardless of $m$).
  - **No Solution:** $k = 3$ and $m \\neq 10$ ($r_A = 2 \\neq r_{{AB}} = 3$).
  - **Infinitely Many Solutions:** $k = 3$ and $m = 10$ ($r_A = r_{{AB}} = 2 < 3$, 1 free variable).
- **Step 3 — Solve for $k = 3, m = 10$:** Let $z = t \\in \\mathbb{{R}}$:
  $$y = 4 - 2t, \\qquad x = 6 - (4 - 2t) - t = 2 + t$$
  **General Solution:** $(x, y, z) = (2 + t,\\; 4 - 2t,\\; t)$.
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಮತ್ತು ರೇಖೀಯ ವ್ಯವಸ್ಥೆಗಳು",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (Rouché–Capelli ಮತ್ತು Diagonalization)
$AX = B$ ರೇಖೀಯ ವ್ಯವಸ್ಥೆಯು ಅನನ್ಯ, ಅನಂತ ಅಥವಾ ಪರಿಹಾರವಿಲ್ಲದ ಪರಿಸ್ಥಿತಿಗಳನ್ನು ರ‍್ಯಾಂಕ್ ಮೂಲಕ ತಿಳಿಸಿ ಹಾಗೂ ಪುನರಾವರ್ತಿತ ಐಗೆನ್‌ಮೌಲ್ಯಗಳಿರುವ ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಯಾವಾಗ ಡಯಾಗೊನಲೈಸ್ ಆಗುವುದಿಲ್ಲ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1 — Rouché–Capelli:** $r_A \\neq r_{{AB}} \\implies$ ಪರಿಹಾರವಿಲ್ಲ; $r_A = r_{{AB}} = n \\implies$ ಅನನ್ಯ ಪರಿಹಾರ; $r_A = r_{{AB}} < n \\implies$ ಅನಂತ ಪರಿಹಾರಗಳು.
- **ಹಂತ 2 — ಡಯಾಗೊನಲೈಜೇಶನ್:** $n$ ರೇಖೀಯವಾಗಿ ಸ್ವತಂತ್ರ (linearly independent) ಐಗೆನ್‌ವೆಕ್ಟರ್‌ಗಳು ಇಲ್ಲದಿದ್ದರೆ $P$ ವಿಲೋಮಗೊಳಿಸಲಾಗುವುದಿಲ್ಲ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ಸಂಖ್ಯಾತ್ಮಕ ವಿಶ್ಲೇಷಣೆ (Cayley-Hamilton $A^{{-1}}$ ಮತ್ತು $A^3$)
$A = \\begin{{pmatrix}} 4 & 1 \\\\ 2 & 3 \\end{{pmatrix}}$ ಗಾಗಿ ಕೇಲಿ-ಹ್ಯಾಮಿಲ್ಟನ್ ಪ್ರಮೇಯವನ್ನು ಪರಿಶೀಲಿಸಿ $A^{{-1}}$ ಮತ್ತು $A^3$ ಲೆಕ್ಕಹಾಕಿ.

{SOL_KN}
- **ಹಂತ 1:** $\\text{{tr}}(A) = 7, \\det(A) = 10 \\implies A^2 - 7A + 10I = 0$.
- **ಹಂತ 2 ($A^{{-1}}$):** $A^{{-1}} = \\frac{{1}}{{10}}(7I - A) = \\frac{{1}}{{10}}\\begin{{pmatrix}} 3 & -1 \\\\ -2 & 4 \\end{{pmatrix}}$.
- **ಹಂತ 3 ($A^3$):** $A^3 = 39A - 70I = \\begin{{pmatrix}} 86 & 39 \\\\ 78 & 47 \\end{{pmatrix}}$.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ/ಪ್ಯಾರಾಮೀಟರ್ ವಿಶ್ಲೇಷಣೆ
$x+y+z=6,\\; x+2y+3z=10,\\; x+2y+kz=m$ ಗೆ ಅನಂತ ಮತ್ತು ಶೂನ್ಯ ಪರಿಹಾರಗಳಾಗುವ $(k, m)$ ಮೌಲ್ಯಗಳನ್ನು ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1 — ರೋ-ರಿಡಕ್ಷನ್ ನಂತರ ಕೊನೆಯ ಸಾಲು:** $[0\\;0\\;(k-3) \\mid (m-10)]$.
- **ಹಂತ 2:** $k=3, m \\neq 10 \\implies$ ಪರಿಹಾರವಿಲ್ಲ; $k=3, m=10 \\implies$ ಅನಂತ ಪರಿಹಾರಗಳು $(2+t, 4-2t, t)$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: आव्यूह और रैखिक निकाय",
            f"""### समस्या 1: वैचारिक चुनौती (Rouché–Capelli और Diagonalization)
$AX = B$ के अद्वितीय, अनंत व कोई हल नहीं की रैंक शर्तें लिखें तथा बताएं कि कोई आव्यूह कब विकर्णीय (diagonalizable) नहीं होता।

{SOL_HI}
- **चरण 1 — रैंक शर्तें:** $r_A \\neq r_{{AB}} \\implies$ कोई हल नहीं; $r_A = r_{{AB}} = n \\implies$ अद्वितीय हल; $r_A = r_{{AB}} < n \\implies$ अनंत हल।
- **चरण 2 — विकर्णीकरण:** यदि $n$ रैखिकतः स्वतंत्र आइगेनवेक्टर न मिलें तो $P$ व्युत्क्रमणीय नहीं होता।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (केली-हैमिल्टन द्वारा $A^{{-1}}$ और $A^3$)
$A = \\begin{{pmatrix}} 4 & 1 \\\\ 2 & 3 \\end{{pmatrix}}$ के लिए केली-हैमिल्टन प्रमेय सत्यापित कर $A^{{-1}}$ और $A^3$ ज्ञात करें।

{SOL_HI}
- **चरण 1:** $\\text{{tr}}(A) = 7, \\det(A) = 10 \\implies A^2 - 7A + 10I = 0$।
- **चरण 2 ($A^{{-1}}$):** $A^{{-1}} = \\frac{{1}}{{10}}(7I - A) = \\frac{{1}}{{10}}\\begin{{pmatrix}} 3 & -1 \\\\ -2 & 4 \\end{{pmatrix}}$।
- **चरण 3 ($A^3$):** $A^3 = 39A - 70I = \\begin{{pmatrix}} 86 & 39 \\\\ 78 & 47 \\end{{pmatrix}}$।
{SOL_END}

---

### समस्या 3: पैरामीटर विश्लेषण
$x+y+z=6,\\; x+2y+3z=10,\\; x+2y+kz=m$ के लिए अनंत हल और कोई हल न होने की शर्तें तथा सामान्य हल ज्ञात करें।

{SOL_HI}
- **चरण 1 — अंतिम पंक्ति:** $[0\\;0\\;(k-3) \\mid (m-10)]$।
- **चरण 2:** $k=3, m \\neq 10 \\implies$ कोई हल नहीं; $k=3, m=10 \\implies$ अनंत हल $(2+t, 4-2t, t)$।
{SOL_END}"""
        ),
    },

    "Differential Calculus": {
        "title": "Challenge Practice Problem Set: Differential Calculus",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಡಿಫರೆನ್ಷಿಯಲ್ ಕ್ಯಾಲ್ಕುಲಸ್",
        "title_hi": "चुनौती अभ्यास समस्या सेट: अवकलन गणित",
        "desc": "Hard-tier Euler's modified homogeneous theorem, Jacobian inverse property J*J'=1, and 2-variable extrema / curvature.",
        "desc_kn": "ಯೂಲರ್‌ನ ಮಾರ್ಪಡಿಸಿದ ಪ್ರಮೇಯ, ಜಾಕೋಬಿಯನ್ $J\\cdot J'=1$, ಗರಿಷ್ಠ/ಕನಿಷ್ಠ ಮೌಲ್ಯಗಳು ಮತ್ತು ವಕ್ರತೆಯ ತ್ರಿಜ್ಯ.",
        "desc_hi": "यूलर का संशोधित प्रमेय, जैकोबियन गुण $J\\cdot J'=1$, दो चर के उच्चिष्ठ/निम्निष्ठ और वक्रता त्रिज्या।",
        "content_en": _doc(
            "Challenge Practice Exercises: Differential Calculus",
            f"""### Problem 1: Conceptual Challenge (Modified Euler's Theorem & Jacobian Inverse Identity)
If $u = \\sin^{{-1}}\\left(\\frac{{x^2 + y^2}}{{x + y}}\\right)$ is not directly homogeneous, explain how Euler's Theorem applies to $f(x, y) = \\sin(u)$ to evaluate $x \\frac{{\\partial u}}{{\\partial x}} + y \\frac{{\\partial u}}{{\\partial y}}$, and state the Hessian condition ($rt - s^2$) distinguishing a saddle point from a local extremum.

{SOL_EN}
- **Step 1 — Transform via $f = \\sin(u)$:** Let $z = \\sin(u) = \\frac{{x^2 + y^2}}{{x + y}}$. Testing $z(tx, ty) = t^1 z(x, y)$ proves $z$ is homogeneous of degree $n = 1$.
- **Step 2 — Apply Euler's Theorem to $z$:**
  $$x \\frac{{\\partial (\\sin u)}}{{\\partial x}} + y \\frac{{\\partial (\\sin u)}}{{\\partial y}} = 1 \\cdot \\sin u \\implies \\cos u \\left(x \\frac{{\\partial u}}{{\\partial x}} + y \\frac{{\\partial u}}{{\\partial y}}\\right) = \\sin u$$
  Dividing by $\\cos u$ gives **$x \\frac{{\\partial u}}{{\\partial x}} + y \\frac{{\\partial u}}{{\\partial y}} = \\tan u$**.
- **Step 3 — Second-Derivative Test ($r = f_{{xx}},\\; s = f_{{xy}},\\; t = f_{{yy}}$):**
  - $rt - s^2 > 0$ & $r < 0 \\implies$ **Local Maximum**; $rt - s^2 > 0$ & $r > 0 \\implies$ **Local Minimum**.
  - $rt - s^2 < 0 \\implies$ **Saddle Point** (no extremum).
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Polar Jacobian $J \\cdot J' = 1$ & Curvature $\\rho$)
Verify the Jacobian identity $J \\cdot J' = 1$ for polar transformation $x = r\\cos\\theta,\\; y = r\\sin\\theta$, and compute the **Radius of Curvature $\\rho$** for $y = x^2$ at the vertex $(0, 0)$ using $\\rho = \\frac{{(1 + y_1^2)^{{3/2}}}}{{|y_2|}}$.

{SOL_EN}
- **Step 1 — Forward Jacobian $J = \\frac{{\\partial(x,y)}}{{\\partial(r,\\theta)}}$:**
  $$J = \\begin{{vmatrix}} \\cos\\theta & -r\\sin\\theta \\\\ \\sin\\theta & r\\cos\\theta \\end{{vmatrix}} = r(\\cos^2\\theta + \\sin^2\\theta) = r$$
- **Step 2 — Inverse Jacobian $J' = \\frac{{\\partial(r,\\theta)}}{{\\partial(x,y)}}$:** From $r = \\sqrt{{x^2 + y^2}}$ and $\\theta = \\tan^{{-1}}(y/x)$:
  $$J' = \\begin{{vmatrix}} x/r & y/r \\\\ -y/r^2 & x/r^2 \\end{{vmatrix}} = \\frac{{x^2 + y^2}}{{r^3}} = \\frac{{r^2}}{{r^3}} = \\frac{{1}}{{r}}$$
  Hence $J \\cdot J' = r \\cdot \\frac{{1}}{{r}} = 1$.
- **Step 3 — Radius of Curvature at $(0, 0)$:** For $y = x^2$: $y_1 = 2x = 0$, $y_2 = 2$.
  $$\\rho = \\frac{{(1 + 0^2)^{{3/2}}}}{{|2|}} = \\frac{{1}}{{2}} = 0.5$$
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Constrained Optimization via Two-Variable Extrema)
Find the dimensions $(x, y, z)$ of an open-top rectangular cooling tank with fixed volume $V = 32\\;\\text{{m}}^3$ that **minimizes total sheet-metal surface area** $S = xy + 2xz + 2yz$, proving it is a true minimum using $rt - s^2 > 0,\\; r > 0$.

{SOL_EN}
- **Step 1 — Eliminate $z$:** Since $xyz = 32$, $z = \\frac{{32}}{{xy}}$. Substitute into $S(x, y)$:
  $$S(x, y) = xy + \\frac{{64}}{{y}} + \\frac{{64}}{{x}}$$
- **Step 2 — Stationary Points ($S_x = 0, S_y = 0$):**
  $$S_x = y - \\frac{{64}}{{x^2}} = 0 \\implies x^2 y = 64; \\qquad S_y = x - \\frac{{64}}{{y^2}} = 0 \\implies xy^2 = 64$$
  Equating gives $x = y$, so $x^3 = 64 \\implies x = 4,\\; y = 4$, and $z = \\frac{{32}}{{16}} = 2$.
- **Step 3 — Second-Derivative Minimum Verification at $(4, 4)$:**
  - $r = S_{{xx}} = \\frac{{128}}{{x^3}} = \\frac{{128}}{{64}} = 2 > 0$
  - $t = S_{{yy}} = \\frac{{128}}{{y^3}} = 2$, $s = S_{{xy}} = 1$
  - $rt - s^2 = (2)(2) - 1^2 = 3 > 0$ and $r = 2 > 0 \\implies$ **Confirmed Local Minimum!**
  - Optimal dimensions: **$4\\;\\text{{m}} \\times 4\\;\\text{{m}} \\times 2\\;\\text{{m}}$**, minimum area $S_{{\\min}} = 48\\;\\text{{m}}^2$.
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಡಿಫರೆನ್ಷಿಯಲ್ ಕ್ಯಾಲ್ಕುಲಸ್",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (ಮಾರ್ಪಡಿಸಿದ ಯೂಲರ್ ಪ್ರಮೇಯ ಮತ್ತು $rt - s^2$)
$u = \\sin^{{-1}}\\left(\\frac{{x^2 + y^2}}{{x + y}}\\right)$ ಗಾಗಿ $x \\frac{{\\partial u}}{{\\partial x}} + y \\frac{{\\partial u}}{{\\partial y}}$ ಅನ್ನು ಯೂಲರ್ ಪ್ರಮೇಯದಿಂದ ಮೌಲ್ಯಮಾಪನ ಮಾಡಿ ಹಾಗೂ ಗರಿಷ್ಠ/ಕನಿಷ್ಠ/ಸ್ಯಾಡಲ್ ಪಾಯಿಂಟ್ ಷರತ್ತುಗಳನ್ನು ತಿಳಿಸಿ.

{SOL_KN}
- **ಹಂತ 1:** $z = \\sin u = \\frac{{x^2+y^2}}{{x+y}}$ ಡಿಗ್ರಿ $n = 1$ ರ ಸಮಘಾತೀಯ ಫಂಕ್ಷನ್ ಆಗಿದೆ.
- **ಹಂತ 2:** $\\cos u (x u_x + y u_y) = 1 \\cdot \\sin u \\implies x u_x + y u_y = \\tan u$.
- **ಹಂತ 3 ($rt - s^2$):** $>0, r<0 \\implies$ ಗರಿಷ್ಠ; $>0, r>0 \\implies$ ಕನಿಷ್ಠ; $<0 \\implies$ ಸ್ಯಾಡಲ್ ಪಾಯಿಂಟ್.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಮಸ್ಯೆ (ಜಾಕೋಬಿಯನ್ $J\\cdot J'=1$ ಮತ್ತು ವಕ್ರತೆಯ ತ್ರಿಜ್ಯ $\\rho$)
$x = r\\cos\\theta,\\; y = r\\sin\\theta$ ಗಾಗಿ $J \\cdot J' = 1$ ಸಾಧಿಸಿ ಹಾಗೂ $(0, 0)$ ನಲ್ಲಿ $y = x^2$ ನ ವಕ್ರತೆಯ ತ್ರಿಜ್ಯ $\\rho$ ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1:** $J = r(\\cos^2\\theta + \\sin^2\\theta) = r$ ಮತ್ತು $J' = \\frac{{x^2 + y^2}}{{r^3}} = \\frac{{1}}{{r}} \\implies J\\cdot J' = 1$.
- **ಹಂತ 2:** $y_1 = 0, y_2 = 2 \\implies \\rho = \\frac{{(1+0)^{{3/2}}}}{{|2|}} = 0.5$.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ/ಆಪ್ಟಿಮೈಸೇಶನ್ ($V = 32\\;\\text{{m}}^3$ ಟ್ಯಾಂಕ್)
$V = 32\\;\\text{{m}}^3$ ಪರಿಮಾಣವಿರುವ ತೆರೆದ ಆಯತಾಕಾರದ ಟ್ಯಾಂಕ್‌ನ ಮೇಲ್ಮೈ ವಿಸ್ತೀರ್ಣ $S = xy + 2xz + 2yz$ ಕನಿಷ್ಠವಾಗುವ ಆಯಾಮಗಳನ್ನು ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1:** $z = 32/(xy) \\implies S(x,y) = xy + 64/y + 64/x$.
- **ಹಂತ 2:** $S_x = 0, S_y = 0 \\implies x = 4, y = 4, z = 2$.
- **ಹಂತ 3:** $r = 2 > 0, t = 2, s = 1 \\implies rt - s^2 = 3 > 0$ (ಕನಿಷ್ಠ $S_{{\\min}} = 48\\;\\text{{m}}^2$).
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: अवकलन गणित",
            f"""### समस्या 1: वैचारिक चुनौती (संशोधित यूलर प्रमेय और $rt - s^2$)
$u = \\sin^{{-1}}\\left(\\frac{{x^2 + y^2}}{{x + y}}\\right)$ के लिए $x \\frac{{\\partial u}}{{\\partial x}} + y \\frac{{\\partial u}}{{\\partial y}}$ निकालें तथा $rt - s^2$ द्वारा उच्चिष्ठ/निम्निष्ठ/सैडल बिंदु की शर्तें लिखें।

{SOL_HI}
- **चरण 1:** $z = \\sin u = \\frac{{x^2+y^2}}{{x+y}}$ घात $n=1$ का समघातीय फलन है।
- **चरण 2:** $\\cos u(x u_x + y u_y) = \\sin u \\implies x u_x + y u_y = \\tan u$।
- **चरण 3:** $rt - s^2 > 0, r < 0$ (उच्चिष्ठ); $r > 0$ (निम्निष्ठ); $rt - s^2 < 0$ (सैडल बिंदु)।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (जैकोबियन $J\\cdot J'=1$ और वक्रता त्रिज्या)
$x = r\\cos\\theta,\\; y = r\\sin\\theta$ के लिए $J \\cdot J' = 1$ सिद्ध करें और $(0,0)$ पर $y = x^2$ की वक्रता त्रिज्या $\\rho$ निकालें।

{SOL_HI}
- **चरण 1:** $J = r$, $J' = \\frac{{x^2+y^2}}{{r^3}} = \\frac{{1}}{{r}} \\implies J\\cdot J' = 1$।
- **चरण 2:** $(0,0)$ पर $y_1=0, y_2=2 \\implies \\rho = \\frac{{(1+0)^{{3/2}}}}{{|2|}} = 0.5$।
{SOL_END}

---

### समस्या 3: डिज़ाइन एवं अनुकूलन ($V = 32\\;\\text{{m}}^3$ टैंक)
$V = 32\\;\\text{{m}}^3$ आयतन वाले खुले आयताकार टैंक के लिए न्यूनतम सतह क्षेत्रफल $S = xy + 2xz + 2yz$ देने वाले आयाम $(x, y, z)$ ज्ञात करें।

{SOL_HI}
- **चरण 1:** $z = 32/(xy) \\implies S(x,y) = xy + 64/y + 64/x$।
- **चरण 2:** $S_x = 0, S_y = 0 \\implies x = 4\\;\\text{{m}}, y = 4\\;\\text{{m}}, z = 2\\;\\text{{m}}$।
- **चरण 3:** $r=2 > 0,\\; rt - s^2 = 3 > 0 \\implies$ न्यूनतम क्षेत्रफल $S_{{\\min}} = 48\\;\\text{{m}}^2$।
{SOL_END}"""
        ),
    },

    "Integral Calculus": {
        "title": "Challenge Practice Problem Set: Integral Calculus",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಇಂಟಿಗ್ರಲ್ ಕ್ಯಾಲ್ಕುಲಸ್",
        "title_hi": "चुनौती अभ्यास समस्या सेट: समाकलन गणित",
        "desc": "Hard-tier order-of-integration reversal, polar double integrals, and Gamma/Beta trigonometric reduction.",
        "desc_kn": "ಇಂಟಿಗ್ರೇಶನ್ ಕ್ರಮ ಬದಲಾವಣೆ, ಪೋಲಾರ್ ಡಬಲ್ ಇಂಟಿಗ್ರಲ್ ಮತ್ತು ಬೀಟಾ/ಗಾಮಾ ಫಂಕ್ಷನ್ ಸವಾಲುಗಳು.",
        "desc_hi": "समाकलन का क्रम परिवर्तन, ध्रुवीय द्वि-समाकलन और बीटा/गामा फलन की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Integral Calculus",
            f"""### Problem 1: Conceptual Challenge (Changing the Order of Integration & Odd Symmetry)
Explain why the iterated integral $\\int_0^1 \\int_y^1 e^{{x^2}} \\, dx \\, dy$ cannot be evaluated directly in elementary closed form in its original order, and show how reversing integration order resolves it. Also verify $\\int_{{-a}}^a x^3 \\cos^2 x \\, dx$ without integrating.

{SOL_EN}
- **Step 1 — Inner Antiderivative Obstacle:** $e^{{x^2}}$ has no elementary antiderivative in $x$, blocking inner integration $\\int_y^1 e^{{x^2}}\\,dx$.
- **Step 2 — Region Sketch & Order Swap:** Region $0 \\le y \\le 1,\\; y \\le x \\le 1$ is the upper-left triangle under $y = x$: rewriting with outer $x \\in [0, 1]$ and inner $y \\in [0, x]$ turns the inner integral into $\\int_0^x e^{{x^2}}\\,dy = x e^{{x^2}}$, easily solved via $u = x^2$!
- **Step 3 — Odd Function Shortcut:** Since $f(-x) = (-x)^3 \\cos^2(-x) = -x^3\\cos^2 x = -f(x)$ over symmetric $[-a, a]$, $\\int_{{-a}}^a x^3\\cos^2 x\\,dx = \\mathbf{{0}}$.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Beta–Gamma Reduction & Polar Area)
Evaluate $I = \\int_0^{{\\pi/2}} \\sin^4\\theta \\cos^2\\theta \\, d\\theta$ using the Beta-Gamma identity, and compute $\\int_0^1 \\int_y^1 e^{{x^2}}\\,dx\\,dy$ after swapping limits.

{SOL_EN}
- **Step 1 — Gamma Formula ($p=4, q=2$):**
  $$I = \\frac{{\\Gamma\\left(\\frac{{4+1}}{{2}}\\right)\\Gamma\\left(\\frac{{2+1}}{{2}}\\right)}}{{2\\Gamma\\left(\\frac{{4+2+2}}{{2}}\\right)}} = \\frac{{\\Gamma(5/2)\\Gamma(3/2)}}{{2\\Gamma(4)}}$$
- **Step 2 — Evaluate Factorials with $\\Gamma(1/2) = \\sqrt{{\\pi}}$:**
  - $\\Gamma(5/2) = \\frac{{3}}{{2}} \\cdot \\frac{{1}}{{2}} \\sqrt{{\\pi}} = \\frac{{3\\sqrt{{\\pi}}}}{{4}}$, $\\Gamma(3/2) = \\frac{{\\sqrt{{\\pi}}}}{{2}}$, $\\Gamma(4) = 3! = 6$.
  $$I = \\frac{{(3\\sqrt{{\\pi}}/4)(\\sqrt{{\\pi}}/2)}}{{2 \\times 6}} = \\frac{{3\\pi / 8}}{{12}} = \\frac{{\\pi}}{{32}}$$
- **Step 3 — Reversed Double Integral:**
  $$\\int_0^1 \\left(\\int_0^x e^{{x^2}}\\,dy\\right)dx = \\int_0^1 x e^{{x^2}}\\,dx = \\left[\\frac{{1}}{{2}}e^{{x^2}}\\right]_0^1 = \\frac{{e - 1}}{{2}}$$
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Polar Coordinate Transformation Over First-Quadrant Disk)
Evaluate the Gaussian-type double integral over the infinite first quadrant $R = \\{{(x,y) : x \\ge 0,\\; y \\ge 0\\}}$ to derive the famous result $\\int_0^{{\\infty}} e^{{-x^2}}\\,dx = \\frac{{\\sqrt{{\\pi}}}}{{2}}$ via polar coordinates ($dx\\,dy = r\\,dr\\,d\\theta$).

{SOL_EN}
- **Step 1 — Square the 1D Integral:** Let $J = \\int_0^{{\\infty}} e^{{-x^2}}\\,dx$. Then:
  $$J^2 = \\left(\\int_0^{{\\infty}} e^{{-x^2}}\\,dx\\right)\\left(\\int_0^{{\\infty}} e^{{-y^2}}\\,dy\\right) = \\int_0^{{\\infty}}\\int_0^{{\\infty}} e^{{-(x^2+y^2)}}\\,dx\\,dy$$
- **Step 2 — Transform to Polar Coordinates ($r \\in [0, \\infty),\\; \\theta \\in [0, \\pi/2]$):**
  $$J^2 = \\int_0^{{\\pi/2}} \\left(\\int_0^{{\\infty}} e^{{-r^2}} r\\,dr\\right) d\\theta$$
- **Step 3 — Substitute $u = r^2$ ($du = 2r\\,dr$):**
  $$\\int_0^{{\\infty}} e^{{-r^2}} r\\,dr = \\frac{{1}}{{2}}\\left[-e^{{-u}}\\right]_0^{{\\infty}} = \\frac{{1}}{{2}}$$
  $$J^2 = \\frac{{\\pi}}{{2}} \\cdot \\frac{{1}}{{2}} = \\frac{{\\pi}}{{4}} \\implies J = \\frac{{\\sqrt{{\\pi}}}}{{2}} \\quad \\text{{(and }}\\Gamma(1/2) = 2J = \\sqrt{{\\pi}}\\text{{!)}}$$
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಇಂಟಿಗ್ರಲ್ ಕ್ಯಾಲ್ಕುಲಸ್",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (ಇಂಟಿಗ್ರೇಶನ್ ಕ್ರಮ ಬದಲಾವಣೆ ಮತ್ತು Odd Rule)
$\\int_0^1 \\int_y^1 e^{{x^2}}\\,dx\\,dy$ ಅನ್ನು ಮೂಲ ಕ್ರಮದಲ್ಲಿ ಏಕೆ ನೇರವಾಗಿ ಬಿಡಿಸಲಾಗುವುದಿಲ್ಲ ಮತ್ತು $\\int_{{-a}}^a x^3\\cos^2 x\\,dx$ ಮೌಲ್ಯವನ್ನು ತಕ್ಷಣ ಹೇಗೆ ಕಂಡುಹಿಡಿಯಬಹುದು ಎಂಬುದನ್ನು ವಿವರಿಸಿ.

{SOL_KN}
- **ಹಂತ 1:** $e^{{x^2}}$ ಗೆ ಪ್ರಾಥಮಿಕ ಆಂಟಿಡೆರಿವೇಟಿವ್ ಇಲ್ಲ; ಮಿತಿಗಳನ್ನು $x \\in [0,1], y \\in [0,x]$ ಗೆ ಬದಲಾಯಿಸಿದಾಗ $\\int_0^x e^{{x^2}}\\,dy = x e^{{x^2}}$ ದೊರೆಯುತ್ತದೆ.
- **ಹಂತ 2:** $x^3\\cos^2 x$ ಬೆಸ (odd) ಫಂಕ್ಷನ್ ಆಗಿರುವುದರಿಂದ $[-a, a]$ ಮೇಲೆ ಇಂಟಿಗ್ರಲ್ = **0**.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಮಸ್ಯೆ (ಬೀಟಾ-ಗಾಮಾ ಮತ್ತು ಕ್ರಮ ಬದಲಾವಣೆ)
$I = \\int_0^{{\\pi/2}} \\sin^4\\theta\\cos^2\\theta\\,d\\theta$ ಹಾಗೂ $\\int_0^1 \\int_y^1 e^{{x^2}}\\,dx\\,dy$ ಮೌಲ್ಯಗಳನ್ನು ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1 (ಗಾಮಾ ಸೂತ್ರ):** $I = \\frac{{\\Gamma(5/2)\\Gamma(3/2)}}{{2\\Gamma(4)}} = \\frac{{(3\\sqrt{{\\pi}}/4)(\\sqrt{{\\pi}}/2)}}{{12}} = \\frac{{\\pi}}{{32}}$.
- **ಹಂತ 2 (ಕ್ರಮ ಬದಲಾವಣೆ):** $\\int_0^1 x e^{{x^2}}\\,dx = \\frac{{e - 1}}{{2}}$.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ಪೋಲಾರ್ ರೂಪಾಂತರ ಸಾಧನೆ
$dx\\,dy = r\\,dr\\,d\\theta$ ಬಳಸಿ $\\int_0^{{\\infty}} e^{{-x^2}}\\,dx = \\frac{{\\sqrt{{\\pi}}}}{{2}}$ ಸಾಧಿಸಿ.

{SOL_KN}
- **ಹಂತ 1:** $J^2 = \\int_0^{{\\pi/2}} \\int_0^{{\\infty}} e^{{-r^2}} r\\,dr\\,d\\theta = \\frac{{\\pi}}{{2}} \\cdot \\frac{{1}}{{2}} = \\frac{{\\pi}}{{4}} \\implies J = \\frac{{\\sqrt{{\\pi}}}}{{2}}$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: समाकलन गणित",
            f"""### समस्या 1: वैचारिक चुनौती (समाकलन क्रम परिवर्तन और विषम सममिति)
$\\int_0^1 \\int_y^1 e^{{x^2}}\\,dx\\,dy$ को मूल क्रम में सीधे हल क्यों नहीं किया जा सकता, और $\\int_{{-a}}^a x^3\\cos^2 x\\,dx$ का मान बिना समाकलन के कैसे निकलता है?

{SOL_HI}
- **चरण 1:** $e^{{x^2}}$ का प्रारंभिक प्रतिअवकलज नहीं होता; सीमाएं $x \\in [0,1], y \\in [0,x]$ में बदलने पर $\\int_0^x e^{{x^2}}\\,dy = x e^{{x^2}}$ मिलता है।
- **चरण 2:** $x^3\\cos^2 x$ विषम फलन (Odd function) है, अतः $[-a, a]$ पर समाकलन = **0**।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (बीटा-गामा सूत्र और क्रम परिवर्तन)
$I = \\int_0^{{\\pi/2}} \\sin^4\\theta\\cos^2\\theta\\,d\\theta$ तथा $\\int_0^1 \\int_y^1 e^{{x^2}}\\,dx\\,dy$ का मान निकालें।

{SOL_HI}
- **चरण 1 (गामा सूत्र):** $I = \\frac{{\\Gamma(5/2)\\Gamma(3/2)}}{{2\\Gamma(4)}} = \\frac{{(3\\sqrt{{\\pi}}/4)(\\sqrt{{\\pi}}/2)}}{{12}} = \\frac{{\\pi}}{{32}}$।
- **चरण 2 (क्रम परिवर्तन):** $\\int_0^1 x e^{{x^2}}\\,dx = \\frac{{e - 1}}{{2}}$।
{SOL_END}

---

### समस्या 3: ध्रुवीय रूपांतरण उपपत्ति
ध्रुवीय निर्देशांक ($dx\\,dy = r\\,dr\\,d\\theta$) द्वारा सिद्ध करें: $\\int_0^{{\\infty}} e^{{-x^2}}\\,dx = \\frac{{\\sqrt{{\\pi}}}}{{2}}$।

{SOL_HI}
- **चरण 1:** $J^2 = \\int_0^{{\\pi/2}} \\int_0^{{\\infty}} e^{{-r^2}} r\\,dr\\,d\\theta = \\frac{{\\pi}}{{2}} \\cdot \\frac{{1}}{{2}} = \\frac{{\\pi}}{{4}} \\implies J = \\frac{{\\sqrt{{\\pi}}}}{{2}}$।
{SOL_END}"""
        ),
    },

    # =========================================================================
    # SUBJECT 4: BASIC CIRCUIT ANALYSIS
    # =========================================================================
    "Ohm's & Kirchhoff's Laws": {
        "title": "Challenge Practice Problem Set: Ohm's & Kirchhoff's Laws",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಓಮ್ ಮತ್ತು ಕಿರ್ಚಾಫ್ ನಿಯಮಗಳು",
        "title_hi": "चुनौती अभ्यास समस्या सेट: ओम और किरचॉफ के नियम",
        "desc": "Hard-tier dependent-source KVL/KCL analysis, R_in test-source extraction, and source-shift design problems.",
        "desc_kn": "ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ KVL/KCL, $R_{in}$ ಪರೀಕ್ಷಾ ಮೂಲ ಮತ್ತು ವಿದ್ಯುತ್ ಸಮತೋಲನ ಸವಾಲುಗಳು.",
        "desc_hi": "निर्भर स्रोत (Dependent source) KVL/KCL, $R_{in}$ परीक्षण स्रोत और शक्ति संरक्षण समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Ohm's & Kirchhoff's Laws",
            f"""### Problem 1: Conceptual Challenge (Dependent Sources & $R_{{in}}$ Test-Source Rule)
Explain why you **cannot** calculate equivalent input resistance $R_{{in}}$ across terminals containing a **dependent source** (such as CCVS $3I_x$) merely by reducing resistors in series/parallel, and state the exact rule for handling independent vs dependent sources during $R_{{in}}$ testing.

{SOL_EN}
- **Step 1 — Dependent Coupling:** A dependent source injects voltage/current proportional to another branch variable ($I_x$ or $V_x$), altering the terminal $V/I$ ratio actively — sometimes producing effective resistance higher, lower, or even negative.
- **Step 2 — Mandatory Test-Source Procedure:**
  1. Deactivate all **independent** sources (Voltage $\\to$ short circuit; Current $\\to$ open circuit).
  2. Keep every **dependent** source strictly **ON**.
  3. Apply a test source $V_{{\\text{{test}}}}$ (e.g., $1\\text{{V}}$) and compute $R_{{in}} = \\frac{{V_{{\\text{{test}}}}}}{{I_{{\\text{{test}}}}}}$.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Dependent CCVS Loop via KVL)
A single closed KVL loop contains a **$20\\text{{V}}$** independent DC voltage source in series with a **$2\\,\\Omega$** resistor, a **$5\\,\\Omega$** resistor, and an aiding/opposing **CCVS dependent source $3I_x$** opposing the loop current $I_x$. Determine $I_x$ and verify **Conservation of Power** ($\\sum P_{{\\text{{supplied}}}} = \\sum P_{{\\text{{absorbed}}}}$).

{SOL_EN}
{SVG_OHM_HARD}
- **Step 1 — Apply KVL Clockwise:** Moving $-$ to $+$ across $20\\text{{V}}$ is $+20\\text{{V}}$ rise; drops across $2\\,\\Omega$, $5\\,\\Omega$, and opposing CCVS $3I_x$ give:
  $$+20 - 2I_x - 5I_x - 3I_x = 0$$
- **Step 2 — Solve for $I_x$:**
  $$10I_x = 20 \\implies I_x = 2\\text{{A}}$$
  *(And CCVS voltage $= 3I_x = 6\\text{{V}}$).*
- **Step 3 — Power Balance Check:**
  - $20\\text{{V}}$ source delivers: $P_{{20V}} = 20 \\times 2 = 40\\text{{W}}$
  - Resistors absorb: $P_{{2\\Omega}} = 2^2(2) = 8\\text{{W}},\\; P_{{5\\Omega}} = 2^2(5) = 20\\text{{W}}$
  - Opposing CCVS ($6\\text{{V}}$ entering $+$ terminal) absorbs: $P_{{\\text{{CCVS}}}} = 6 \\times 2 = 12\\text{{W}}$
  - Total absorbed $= 8 + 20 + 12 = \\mathbf{{40\\text{{W}}}} = P_{{\\text{{delivered}}}}$!
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Thevenin $R_{{in}}$ Extraction with Dependent VCCS)
Consider a two-node terminal network where a $4\\,\\Omega$ resistor is in parallel with a $12\\,\\Omega$ resistor and a dependent current source $I_d = 0.25\\,V_t$ leaves the upper terminal back to ground (where $V_t$ is the terminal voltage). Compute $R_{{in}} = V_t / I_t$ and design a single load resistor $R_L$ for maximum power transfer.

{SOL_EN}
- **Step 1 — Apply Test Voltage $V_t$ at Terminal:** Total test current $I_t$ entering the upper node splits by **KCL**:
  $$I_t = \\frac{{V_t}}{{4}} + \\frac{{V_t}}{{12}} + 0.25\\,V_t$$
- **Step 2 — Simplify Equivalent Conductance:**
  $$I_t = V_t(0.25 + 0.0833 + 0.25) = V_t \\left(\\frac{{3 + 1 + 3}}{{12}}\\right) = \\frac{{7}}{{12}} V_t$$
- **Step 3 — Equivalent Input Resistance & Maximum Power Design:**
  $$R_{{in}} = \\frac{{V_t}}{{I_t}} = \\frac{{12}}{{7}} \\approx 1.714\\,\\Omega$$
  By Maximum Power Transfer, choose **$R_L = R_{{in}} = 1.714\\,\\Omega$**.
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಓಮ್ ಮತ್ತು ಕಿರ್ಚಾಫ್ ನಿಯಮಗಳು",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ ಮತ್ತು $R_{{in}}$ ಪರೀಕ್ಷೆ)
ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ ಇರುವ ಸರ್ಕ್ಯೂಟ್‌ನಲ್ಲಿ ಸರಣಿ/ಸಮಾನಾಂತರ ರೆಸಿಸ್ಟರ್ ನಿಯಮದಿಂದ ಮಾತ್ರ $R_{{in}}$ ಏಕೆ ಕಂಡುಹಿಡಿಯಲು ಸಾಧ್ಯವಿಲ್ಲ? ಸರಿಯಾದ ವಿಧಾನವನ್ನು ತಿಳಿಸಿ.

{SOL_KN}
- **ಹಂತ 1:** ಸ್ವತಂತ್ರ (independent) ವೋಲ್ಟೇಜ್ ಮೂಲಗಳನ್ನು ಶಾರ್ಟ್ ಮಾಡಿ ಮತ್ತು ಕರೆಂಟ್ ಮೂಲಗಳನ್ನು ಓಪನ್ ಮಾಡಿ, ಆದರೆ **ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ ಅನ್ನು ಆನ್ ಆಗಿಯೇ ಇಡಿ**.
- **ಹಂತ 2:** ಟರ್ಮಿನಲ್‌ನಲ್ಲಿ $V_{{\\text{{test}}}}$ ಅನ್ವಯಿಸಿ $R_{{in}} = V_{{\\text{{test}}}} / I_{{\\text{{test}}}}$ ಲೆಕ್ಕಹಾಕಿ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಮಸ್ಯೆ (CCVS $3I_x$ ಸಹಿತ KVL ಲೂಪ್)
$20\\text{{V}}$ ಮೂಲ, $2\\,\\Omega$, $5\\,\\Omega$ ಮತ್ತು ವಿರೋಧಿಸುವ CCVS $3I_x$ ಇರುವ ಲೂಪ್‌ನಲ್ಲಿ $I_x$ ಹಾಗೂ ವಿದ್ಯುತ್ ಸಮತೋಲನವನ್ನು (Power Balance) ಪರಿಶೀಲಿಸಿ.

{SOL_KN}
{SVG_OHM_HARD}
- **ಹಂತ 1 (KVL):** $+20 - 2I_x - 5I_x - 3I_x = 0 \\implies 10I_x = 20 \\implies \\mathbf{{I_x = 2\\text{{A}}}}$.
- **ಹಂತ 2 (ವಿದ್ಯುತ್ ಸಮತೋಲನ):** ನೀಡಿದ ಶಕ್ತಿ $= 20 \\times 2 = 40\\text{{W}}$; ಹೀರಿಕೊಂಡ ಶಕ್ತಿ $= 8\\text{{W}} + 20\\text{{W}} + (6 \\times 2)\\text{{W}} = 40\\text{{W}}$.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ ($R_{{in}}$ ಮತ್ತು ಗರಿಷ್ಠ ವಿದ್ಯುತ್ ವರ್ಗಾವಣೆ)
$4\\,\\Omega \\parallel 12\\,\\Omega$ ಜೊತೆ $0.25\\,V_t$ ಡಿಪೆಂಡೆಂಟ್ ಕರೆಂಟ್ ಸೋರ್ಸ್ ಇದ್ದರೆ $R_{{in}} = V_t / I_t$ ಮತ್ತು ಗರಿಷ್ಠ ಪವರ್ ಲೋಡ್ $R_L$ ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1 (KCL):** $I_t = \\frac{{V_t}}{{4}} + \\frac{{V_t}}{{12}} + 0.25\\,V_t = \\frac{{7}}{{12}}V_t$.
- **ಹಂತ 2:** $R_{{in}} = \\frac{{12}}{{7}} \\approx 1.714\\,\\Omega \\implies R_L = 1.714\\,\\Omega$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: ओम और किरचॉफ के नियम",
            f"""### समस्या 1: वैचारिक चुनौती (निर्भर स्रोत और $R_{{in}}$ परीक्षण)
निर्भर स्रोत (Dependent source) वाले परिपथ में केवल श्रेणी/समानांतर प्रतिरोध नियम से $R_{{in}}$ क्यों नहीं निकाला जा सकता? सही विधि लिखें।

{SOL_HI}
- **चरण 1:** सभी स्वतंत्र स्रोतों को निष्क्रिय करें (वोल्टेज $\\to$ शॉर्ट, करंट $\\to$ ओपन), पर **निर्भर स्रोत को चालू रखें**।
- **चरण 2:** टर्मिनल पर $V_{{\\text{{test}}}}$ लगाकर $R_{{in}} = V_{{\\text{{test}}}} / I_{{\\text{{test}}}}$ निकालें।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (CCVS $3I_x$ सहित KVL लूप)
$20\\text{{V}}$ स्रोत, $2\\,\\Omega$, $5\\,\\Omega$ और विरोधी CCVS $3I_x$ वाले लूप में $I_x$ ज्ञात कर शक्ति संरक्षण सत्यापित करें।

{SOL_HI}
{SVG_OHM_HARD}
- **चरण 1 (KVL):** $+20 - 2I_x - 5I_x - 3I_x = 0 \\implies 10I_x = 20 \\implies \\mathbf{{I_x = 2\\text{{A}}}}$।
- **चरण 2 (शक्ति संतुलन):** प्रदत्त शक्ति $= 20 \\times 2 = 40\\text{{W}}$; अवशोषित $= 8 + 20 + 12 = 40\\text{{W}}$।
{SOL_END}

---

### समस्या 3: डिज़ाइन ($R_{{in}}$ और अधिकतम शक्ति अंतरण)
$4\\,\\Omega \\parallel 12\\,\\Omega$ के साथ $0.25\\,V_t$ निर्भर धारा स्रोत होने पर $R_{{in}} = V_t / I_t$ तथा इष्टतम लोड $R_L$ निकालें।

{SOL_HI}
- **चरण 1 (KCL):** $I_t = \\frac{{V_t}}{{4}} + \\frac{{V_t}}{{12}} + 0.25\\,V_t = \\frac{{7}}{{12}}V_t$।
- **चरण 2:** $R_{{in}} = \\frac{{12}}{{7}} \\approx 1.714\\,\\Omega \\implies R_L = 1.714\\,\\Omega$।
{SOL_END}"""
        ),
    },

    "Series-Parallel Circuit Analysis": {
        "title": "Challenge Practice Problem Set: Series-Parallel Circuit Analysis",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಸೀರೀಸ್-ಪ್ಯಾರಲಲ್ ಸರ್ಕ್ಯೂಟ್ ವಿಶ್ಲೇಷಣೆ",
        "title_hi": "चुनौती अभ्यास समस्या सेट: श्रेणी-समानांतर परिपथ विश्लेषण",
        "desc": "Hard-tier unbalanced Wheatstone bridge Delta-Star reduction, infinite resistor ladder fixed-point, and VDR/CDR synthesis.",
        "desc_kn": "ಅಸಮತೋಲಿತ ವೀಟ್‌ಸ್ಟೋನ್ ಬ್ರಿಡ್ಜ್ $\\Delta \\to Y$ ರೂಪಾಂತರ, ಅನಂತ ಲ್ಯಾಡರ್ ನೆಟ್‌ವರ್ಕ್ ಮತ್ತು VDR/CDR ಸವಾಲುಗಳು.",
        "desc_hi": "असंतुलित व्हीटस्टोन ब्रिज डेल्टा-स्टार रूपांतरण, अनंत सीढ़ी नेटवर्क और VDR/CDR की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Series-Parallel Circuit Analysis",
            f"""### Problem 1: Conceptual Challenge (Unbalanced Bridge & Why Pure Series-Parallel Fails)
In an **unbalanced Wheatstone bridge**, explain why the bridge resistor between the two midpoints is neither strictly in series nor in parallel with adjacent bridge arms, and state the **Delta-to-Star ($\\Delta \\to Y$)** vs **Star-to-Delta ($Y \\to \\Delta$)** conversion formulas that unlock reduction.

{SOL_EN}
- **Step 1 — Topological Deadlock:** Because bridge current $I_g \\neq 0$ flows through the central bridge branch $R_5$, the top-left and bottom-left resistors carry different currents (not in series), while sharing only one end node (not in parallel).
- **Step 2 — Exact $\\Delta \\leftrightarrow Y$ Identities:**
  $$R_Y = \\frac{{R_a R_b}}{{R_a + R_b + R_c}}, \\qquad R_\\Delta = \\frac{{R_1 R_2 + R_2 R_3 + R_3 R_1}}{{R_{{\\text{{opp}}}}}}$$
  Replacing either the left or right $\\Delta$ triad by an equivalent $Y$ eliminates the closed triangle and turns the remaining branches into pure series-parallel paths.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Delta-Star Unbalanced Bridge & Infinite Ladder)
1. A symmetric Delta network has $R_{{ab}} = 10\\,\\Omega,\\; R_{{bc}} = 20\\,\\Omega,\\; R_{{ca}} = 30\\,\\Omega$. Compute Star resistance $R_a$ (connected between nodes $a$ and neutral, adjacent to $R_{{ab}}$ and $R_{{ca}}$).
2. An infinite ladder repeats series $1\\,\\Omega$ and shunt $2\\,\\Omega$ resistors indefinitely. Compute its input resistance $R_{{eq}}$.

{SOL_EN}
{SVG_SP_HARD}
- **Step 1 — $\\Delta \\to Y$ Star Branch $R_a$:**
  $$R_a = \\frac{{R_{{ab}} \\cdot R_{{ca}}}}{{R_{{ab}} + R_{{bc}} + R_{{ca}}}} = \\frac{{10 \\times 30}}{{10 + 20 + 30}} = \\frac{{300}}{{60}} = \\mathbf{{5\\,\\Omega}}$$
- **Step 2 — Infinite Ladder Self-Similarity Equation:** Cutting after the first $1\\,\\Omega$ series + $2\\,\\Omega$ shunt stage leaves an identical infinite ladder of resistance $R_{{eq}}$ in parallel with $2\\,\\Omega$:
  $$R_{{eq}} = 1 + (2 \\parallel R_{{eq}}) = 1 + \\frac{{2 R_{{eq}}}}{{2 + R_{{eq}}}}$$
- **Step 3 — Solve Positive Root:**
  $$R_{{eq}}(2 + R_{{eq}}) = 2 + R_{{eq}} + 2R_{{eq}} \\implies R_{{eq}}^2 - R_{{eq}} - 2 = 0$$
  $$(R_{{eq}} - 2)(R_{{eq}} + 1) = 0 \\implies \\mathbf{{R_{{eq}} = 2\\,\\Omega}} \\quad (R_{{eq}} > 0)$$
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (VDR & CDR Loaded Divider Design)
Design a resistor network driven by a **$60\\text{{V}}$** DC source using $R_3 = 6\\,\\Omega$ in series with a parallel pair $(R_1 = 6\\,\\Omega \\parallel R_2 = 12\\,\\Omega)$, compute total current, power dissipated in $R_2$, and check $R_{{eq}} < \\min(R_1, R_2)$ for the parallel sub-block.

{SOL_EN}
- **Step 1 — Parallel Block $R_p = R_1 \\parallel R_2$:**
  $$R_p = \\frac{{6 \\times 12}}{{6 + 12}} = \\frac{{72}}{{18}} = 4\\,\\Omega \\quad (4\\,\\Omega < 6\\,\\Omega \\checkmark)$$
- **Step 2 — Total Equivalent Resistance & Source Current:**
  $$R_{{total}} = R_3 + R_p = 6 + 4 = 10\\,\\Omega \\implies I_{{\\text{{total}}}} = \\frac{{60\\text{{V}}}}{{10\\,\\Omega}} = 6\\text{{A}}$$
- **Step 3 — Current Divider Rule (CDR) for $I_2$ in $R_2 = 12\\,\\Omega$:**
  $$I_2 = I_{{\\text{{total}}}} \\cdot \\frac{{R_1}}{{R_1 + R_2}} = 6 \\cdot \\frac{{6}}{{6 + 12}} = 2\\text{{A}}$$
- **Step 4 — Power in $R_2$ (Verify VDR $V_p = 60 \\times \\frac{{4}}{{10}} = 24\\text{{V}}$):**
  $$P_{{R2}} = I_2^2 R_2 = 2^2(12) = \\mathbf{{48\\text{{W}}}} = \\frac{{24^2}}{{12}}$$
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಸೀರೀಸ್-ಪ್ಯಾರಲಲ್ ಸರ್ಕ್ಯೂಟ್ ವಿಶ್ಲೇಷಣೆ",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (ಅಸಮತೋಲಿತ ಬ್ರಿಡ್ಜ್ ಮತ್ತು $\\Delta \\to Y$)
ಅಸಮತೋಲಿತ ವೀಟ್‌ಸ್ಟೋನ್ ಬ್ರಿಡ್ಜ್ ಅನ್ನು ಕೇವಲ ಸೀರೀಸ್-ಪ್ಯಾರಲಲ್ ನಿಯಮಗಳಿಂದ ಏಕೆ ಕಡಿಮೆ ಮಾಡಲಾಗುವುದಿಲ್ಲ ಮತ್ತು $\\Delta \\leftrightarrow Y$ ಸೂತ್ರಗಳು ಹೇಗೆ ಸಹಾಯ ಮಾಡುತ್ತವೆ?

{SOL_KN}
- **ಹಂತ 1:** ಮಧ್ಯದ ಬ್ರಾಂಚ್‌ನಲ್ಲಿ ಕರೆಂಟ್ ಹರಿಯುವುದರಿಂದ ಶಾಖೆಗಳು ಸೀರೀಸ್ ಅಥವಾ ಪ್ಯಾರಲಲ್ ಆಗಿರುವುದಿಲ್ಲ.
- **ಹಂತ 2:** $R_Y = \\frac{{R_a R_b}}{{R_a + R_b + R_c}}$ ಬಳಸಿ ತ್ರಿಕೋನವನ್ನು ಸ್ಟಾರ್ ಆಗಿ ಪರಿವರ್ತಿಸಿದರೆ ಸರ್ಕ್ಯೂಟ್ ಸರಳವಾಗುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ಸಂಖ್ಯಾತ್ಮಕ ಸಮಸ್ಯೆ ($\\Delta \\to Y$ ಮತ್ತು ಅನಂತ ಲ್ಯಾಡರ್)
1. $R_{{ab}}=10\\,\\Omega, R_{{bc}}=20\\,\\Omega, R_{{ca}}=30\\,\\Omega$ ಡೆಲ್ಟಾಗೆ $R_a$ ಕಂಡುಹಿಡಿಯಿರಿ.
2. ಸೀರೀಸ್ $1\\,\\Omega$ ಮತ್ತು ಶಂಟ್ $2\\,\\Omega$ ಪುನರಾವರ್ತಿಸುವ ಅನಂತ ಲ್ಯಾಡರ್‌ನ $R_{{eq}}$ ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
{SVG_SP_HARD}
- **ಹಂತ 1:** $R_a = \\frac{{10 \\times 30}}{{10 + 20 + 30}} = \\frac{{300}}{{60}} = \\mathbf{{5\\,\\Omega}}$.
- **ಹಂತ 2:** $R_{{eq}} = 1 + (2 \\parallel R_{{eq}}) \\implies R_{{eq}}^2 - R_{{eq}} - 2 = 0 \\implies \\mathbf{{R_{{eq}} = 2\\,\\Omega}}$.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ ($60\\text{{V}}$ VDR/CDR ಸರ್ಕ್ಯೂಟ್)
$60\\text{{V}}$ ಮೂಲ, ಸೀರೀಸ್ $R_3=6\\,\\Omega$ ಮತ್ತು ಸಮಾನಾಂತರ $(6\\,\\Omega \\parallel 12\\,\\Omega)$ ಸರ್ಕ್ಯೂಟ್‌ನಲ್ಲಿ $12\\,\\Omega$ ನಲ್ಲಿನ ಕರೆಂಟ್ $I_2$ ಮತ್ತು ಪವರ್ $P_{{R2}}$ ಲೆಕ್ಕಹಾಕಿ.

{SOL_KN}
- **ಹಂತ 1:** $R_p = \\frac{{6 \\times 12}}{{18}} = 4\\,\\Omega$, $R_{{total}} = 10\\,\\Omega \\implies I_{{\\text{{total}}}} = 6\\text{{A}}$.
- **ಹಂತ 2 (CDR):** $I_2 = 6 \\cdot \\frac{{6}}{{18}} = 2\\text{{A}}$, $P_{{R2}} = 2^2(12) = \\mathbf{{48\\text{{W}}}}$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: श्रेणी-समानांतर परिपथ विश्लेषण",
            f"""### समस्या 1: वैचारिक चुनौती (असंतुलित ब्रिज और $\\Delta \\to Y$)
असंतुलित व्हीटस्टोन ब्रिज को सीधे श्रेणी/समानांतर से क्यों नहीं घटाया जा सकता और $\\Delta \\leftrightarrow Y$ रूपांतरण कैसे काम करता है?

{SOL_HI}
- **चरण 1:** केंद्रीय शाखा में धारा बहने से भुजाएं न तो शुद्ध श्रेणी में होती हैं न समानांतर में।
- **चरण 2:** $R_Y = \\frac{{R_a R_b}}{{R_a + R_b + R_c}}$ से डेल्टा को स्टार में बदलकर परिपथ सरल किया जाता है।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण ($\\Delta \\to Y$ एवं अनंत सीढ़ी नेटवर्क)
1. $R_{{ab}}=10\\,\\Omega, R_{{bc}}=20\\,\\Omega, R_{{ca}}=30\\,\\Omega$ के लिए $R_a$ निकालें।
2. श्रेणी $1\\,\\Omega$ व शंट $2\\,\\Omega$ की अनंत सीढ़ी का $R_{{eq}}$ ज्ञात करें।

{SOL_HI}
{SVG_SP_HARD}
- **चरण 1:** $R_a = \\frac{{10 \\times 30}}{{60}} = \\mathbf{{5\\,\\Omega}}$।
- **चरण 2:** $R_{{eq}} = 1 + (2 \\parallel R_{{eq}}) \\implies R_{{eq}}^2 - R_{{eq}} - 2 = 0 \\implies \\mathbf{{R_{{eq}} = 2\\,\\Omega}}$।
{SOL_END}

---

### समस्या 3: डिज़ाइन ($60\\text{{V}}$ VDR/CDR नेटवर्क)
$60\\text{{V}}$ स्रोत, श्रेणी $R_3=6\\,\\Omega$ तथा $(6\\,\\Omega \\parallel 12\\,\\Omega)$ में $12\\,\\Omega$ की धारा $I_2$ और शक्ति $P_{{R2}}$ निकालें।

{SOL_HI}
- **चरण 1:** $R_p = 4\\,\\Omega$, $R_{{total}} = 10\\,\\Omega \\implies I_{{\\text{{total}}}} = 6\\text{{A}}$।
- **चरण 2:** $I_2 = 6 \\cdot \\frac{{6}}{{18}} = 2\\text{{A}}$, $P_{{R2}} = 2^2(12) = \\mathbf{{48\\text{{W}}}}$।
{SOL_END}"""
        ),
    },

    "Mesh & Nodal Analysis": {
        "title": "Challenge Practice Problem Set: Mesh & Nodal Analysis",
        "title_kn": "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಮೆಶ್ ಮತ್ತು ನೋಡಲ್ ವಿಶ್ಲೇಷಣೆ",
        "title_hi": "चुनौती अभ्यास समस्या सेट: मेश और नोडल विश्लेषण",
        "desc": "Hard-tier Supernode / Supermesh constraint equations, planar mesh count M = B - N + 1, and matrix Cramer solutions.",
        "desc_kn": "ಸೂಪರ್‌ನೋಡ್/ಸೂಪರ್‌ಮೆಶ್ ನಿರ್ಬಂಧ ಸಮೀಕರಣಗಳು, $M=B-N+1$ ಮತ್ತು ಕ್ರೇಮರ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಪರಿಹಾರಗಳು.",
        "desc_hi": "सुपरनोड/सुपरमेश समीकरण, $M = B - N + 1$ और मैट्रिक्स क्रेमर विश्लेषण की समस्याएं।",
        "content_en": _doc(
            "Challenge Practice Exercises: Mesh & Nodal Analysis",
            f"""### Problem 1: Conceptual Challenge (Choosing Mesh vs Nodal + Supernode Constraint)
For a planar circuit with $B = 7$ branches and $N = 5$ nodes containing an ideal voltage source connected directly between two non-reference essential nodes $V_1$ and $V_2$, compute the number of independent **Mesh** vs **Nodal** equations ($M = B - N + 1$ vs $E = N - 1$) and explain how a **Supernode** bypasses the unknown source current.

{SOL_EN}
- **Step 1 — Equation Count Comparison:**
  - Independent Mesh Equations: $M = B - N + 1 = 7 - 5 + 1 = \\mathbf{{3}}$ loops.
  - Nodal Equations: $E = N - 1 = 5 - 1 = 4$ non-reference nodes, **reduced by 1 constraint** per floating voltage source!
- **Step 2 — Supernode Mechanics:** An ideal voltage source has zero internal resistance, so its branch current cannot be written directly as $(V_1 - V_2)/R$. Enclosing both nodes $V_1$ and $V_2$ inside a single dashed **Supernode** surface applies KCL to the *combined boundary* (summing all external branch currents to zero), paired with the algebraic constraint $V_1 - V_2 = V_s$.
{SOL_END}

---

### Problem 2: Numerical / Analytical Problem (Two-Mesh Matrix & Supernode Solution)
Solve **both** circuits below:
1. **Supernode Circuit:** Nodes $V_1, V_2$ share an ideal $10\\text{{V}}$ source ($+$ at $V_1$, $-$ at $V_2$). Node $V_1$ receives a $4\\text{{A}}$ source from ground and connects via $2\\,\\Omega$ to ground; node $V_2$ connects via $6\\,\\Omega$ to ground. Find $V_1$ and $V_2$.
2. **Two-Mesh Circuit:** Mesh 1 ($20\\text{{V}}$ source, $4\\,\\Omega$, shared $6\\,\\Omega$) and Mesh 2 (shared $6\\,\\Omega$, $2\\,\\Omega$, opposing $10\\text{{V}}$ source). Find $I_1$ and $I_2$.

{SOL_EN}
{SVG_MN_HARD}
- **Part 1 — Supernode Solution:**
  - Constraint Equation: $V_1 - V_2 = 10 \\implies V_1 = V_2 + 10$.
  - Combined Supernode KCL (currents leaving = 0):
    $$-4 + \\frac{{V_1}}{{2}} + \\frac{{V_2}}{{6}} = 0 \\implies 3V_1 + V_2 = 24$$
  - Substitute $V_1 = V_2 + 10$: $3(V_2 + 10) + V_2 = 24 \\implies 4V_2 = -6 \\implies \\mathbf{{V_2 = -1.5\\text{{V}}}},\\; \\mathbf{{V_1 = 8.5\\text{{V}}}}$.
- **Part 2 — Two-Mesh Matrix Solution:**
  $$\\begin{{pmatrix}} 10 & -6 \\\\ -6 & 8 \\end{{pmatrix}} \\begin{{pmatrix}} I_1 \\\\ I_2 \\end{{pmatrix}} = \\begin{{pmatrix}} 20 \\\\ -10 \\end{{pmatrix}}$$
  - $\\Delta = 80 - 36 = 44$
  - $I_1 = \\frac{{160 - 60}}{{44}} = \\frac{{100}}{{44}} \\approx 2.27\\text{{A}}, \\qquad I_2 = \\frac{{-100 + 120}}{{44}} = \\frac{{20}}{{44}} \\approx 0.45\\text{{A}}$
{SOL_END}

---

### Problem 3: Design / Synthesis Problem (Supermesh Equations + Shared Branch Verification)
Two adjacent meshes share a vertical branch containing an upward **$4\\text{{A}}$** independent current source ($I_2$ enters top right, $I_1$ goes down on shared branch so $I_2 - I_1 = 4\\text{{A}}$). Mesh 1 has a $30\\text{{V}}$ source and $4\\,\\Omega$ resistor; Mesh 2 has an $8\\,\\Omega$ resistor returning to ground. Write the **Supermesh KVL + KCL constraint** system and solve for $I_1, I_2$ and the power delivered by the $30\\text{{V}}$ source.

{SOL_EN}
- **Step 1 — KCL Constraint at Shared Branch:**
  $$I_2 - I_1 = 4 \\implies I_2 = I_1 + 4$$
- **Step 2 — Outer Supermesh KVL Loop:**
  $$30 - 4I_1 - 8I_2 = 0 \\implies 4I_1 + 8I_2 = 30$$
- **Step 3 — Solve Simultaneously:**
  $$4I_1 + 8(I_1 + 4) = 30 \\implies 12I_1 = -2 \\implies I_1 = -\\frac{{1}}{{6}} \\approx -0.167\\text{{A}}, \\qquad I_2 = 4 - \\frac{{1}}{{6}} = \\frac{{23}}{{6}} \\approx 3.833\\text{{A}}$$
- **Step 4 — Power Delivered by $30\\text{{V}}$ Source:**
  $$P_{{30V}} = 30 \\cdot I_1 = 30 \\cdot \\left(-\\frac{{1}}{{6}}\\right) = -5\\text{{W}} \\quad (\\text{{absorbs }} 5\\text{{W from the }} 4\\text{{A}} \\text{{ current source!}})$$
{SOL_END}"""
        ),
        "content_kn": _doc(
            "ಸವಾಲಿನ ಅಭ್ಯಾಸ ಪ್ರಶ್ನೆಗಳು: ಮೆಶ್ ಮತ್ತು ನೋಡಲ್ ವಿಶ್ಲೇಷಣೆ",
            f"""### ಸಮಸ್ಯೆ 1: ಪರಿಕಲ್ಪನಾತ್ಮಕ ಸವಾಲು (ಸೂಪರ್‌ನೋಡ್ ಮತ್ತು $M = B - N + 1$)
$B=7, N=5$ ಸರ್ಕ್ಯೂಟ್‌ನಲ್ಲಿ ಎಷ್ಟು ಮೆಶ್ ಸಮೀಕರಣಗಳು ಬೇಕು ಮತ್ತು ಎರಡು ನೋಡ್‌ಗಳ ನಡುವಿನ ವೋಲ್ಟೇಜ್ ಮೂಲವನ್ನು ಸೂಪರ್‌ನೋಡ್ ಹೇಗೆ ನಿರ್ವಹಿಸುತ್ತದೆ?

{SOL_KN}
- **ಹಂತ 1:** $M = 7 - 5 + 1 = \\mathbf{{3}}$ ಮೆಶ್ ಸಮೀಕರಣಗಳು.
- **ಹಂತ 2:** ಸೂಪರ್‌ನೋಡ್ ಎರಡೂ ನೋಡ್‌ಗಳನ್ನು ಒಳಗೊಂಡು ಸಂಯುಕ್ತ KCL ಸಮೀಕರಣ ಮತ್ತು $V_1 - V_2 = V_s$ ನಿರ್ಬಂಧವನ್ನು ಬಳಸುತ್ತದೆ.
{SOL_END}

---

### ಸಮಸ್ಯೆ 2: ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಮಸ್ಯೆ (ಸೂಪರ್‌ನೋಡ್ $10\\text{{V}}$)
$V_1 - V_2 = 10\\text{{V}}$ ಮತ್ತು ಸಂಯುಕ್ತ KCL $-4 + \\frac{{V_1}}{{2}} + \\frac{{V_2}}{{6}} = 0$ ನಿಂದ $V_1, V_2$ ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
{SVG_MN_HARD}
- **ಹಂತ 1:** $3V_1 + V_2 = 24$ ನಲ್ಲಿ $V_1 = V_2 + 10$ ಹಾಕಿದಾಗ $4V_2 = -6$.
- **ಹಂತ 2:** $\\mathbf{{V_2 = -1.5\\text{{V}}}},\\; \\mathbf{{V_1 = 8.5\\text{{V}}}}$.
{SOL_END}

---

### ಸಮಸ್ಯೆ 3: ವಿನ್ಯಾಸ (ಸೂಪರ್‌ಮೆಶ್ $I_2 - I_1 = 4\\text{{A}}$)
$I_2 - I_1 = 4$ ಮತ್ತು $4I_1 + 8I_2 = 30$ ಸೂಪರ್‌ಮೆಶ್ ಸಮೀಕರಣಗಳಿಂದ $I_1, I_2$ ಕಂಡುಹಿಡಿಯಿರಿ.

{SOL_KN}
- **ಹಂತ 1:** $4I_1 + 8(I_1 + 4) = 30 \\implies 12I_1 = -2 \\implies I_1 \\approx -0.167\\text{{A}},\\; I_2 \\approx 3.833\\text{{A}}$.
{SOL_END}"""
        ),
        "content_hi": _doc(
            "चुनौती अभ्यास समस्याएं: मेश और नोडल विश्लेषण",
            f"""### समस्या 1: वैचारिक चुनौती (सुपरनोड और $M = B - N + 1$)
$B=7, N=5$ परिपथ में कितने मेश समीकरण होंगे और दो नॉन-रेफरेंस नोड्स के बीच वोल्टेज स्रोत को सुपरनोड कैसे हल करता है?

{SOL_HI}
- **चरण 1:** $M = 7 - 5 + 1 = \\mathbf{{3}}$ मेश समीकरण।
- **चरण 2:** सुपरनोड दोनों नोड्स को घेरकर संयुक्त KCL और $V_1 - V_2 = V_s$ प्रतिबंध समीकरण का उपयोग करता है।
{SOL_END}

---

### समस्या 2: संख्यात्मक विश्लेषण (सुपरनोड $10\\text{{V}}$)
$V_1 - V_2 = 10\\text{{V}}$ तथा $-4 + \\frac{{V_1}}{{2}} + \\frac{{V_2}}{{6}} = 0$ से $V_1, V_2$ निकालें।

{SOL_HI}
{SVG_MN_HARD}
- **चरण 1:** $3(V_2 + 10) + V_2 = 24 \\implies 4V_2 = -6$।
- **चरण 2:** $\\mathbf{{V_2 = -1.5\\text{{V}}}},\\; \\mathbf{{V_1 = 8.5\\text{{V}}}}$।
{SOL_END}

---

### समस्या 3: डिज़ाइन (सुपरमेश $I_2 - I_1 = 4\\text{{A}}$)
$I_2 - I_1 = 4$ और $4I_1 + 8I_2 = 30$ से $I_1, I_2$ तथा $30\\text{{V}}$ स्रोत की शक्ति निकालें।

{SOL_HI}
- **चरण 1:** $4I_1 + 8(I_1 + 4) = 30 \\implies I_1 = -1/6\\text{{A}} \\approx -0.167\\text{{A}},\\; I_2 \\approx 3.833\\text{{A}}$।
- **चरण 2:** $P_{{30V}} = 30 \\times (-1/6) = -5\\text{{W}}$।
{SOL_END}"""
        ),
    },
})
