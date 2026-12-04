r"""
Tiered Trilingual Engineering Study Notes (Medium & Hard Tiers)
===============================================================
Provides topic-specific VTU-aligned:
- Medium (Applied Problem Solving)
- Hard (Advanced & Exam Mastery)

across all 14 syllabus topics in English (en), Kannada (kn), and Hindi (hi).
Used by seed.py, scripts/populate_complete_study_notes.py, and the Faculty AI Draft Generator.
"""

_TOPIC_SPECS = {
    "Arrays in C": {
        "subject": "C Programming",
        "en": {
            "med_focus": "2D row-major address computation, passing 2D arrays to functions with fixed column bounds (`int a[][COLS]`), in-place two-pointer reversal, and binary search boundary invariants.",
            "med_formula": "$$\\text{Row-Major Address}(A[i][j]) = B + ((i \\times C) + j) \\times \\text{sizeof}(T)$$",
            "med_code": """#include <stdio.h>
void reverse_in_place(int a[], int n) {
    int l = 0, r = n - 1;
    while (l < r) {
        int tmp = a[l];
        a[l++] = a[r];
        a[r--] = tmp;
    }
}
int main() {
    int m[2][3] = {{1, 2, 3}, {4, 5, 6}};
    reverse_in_place(m[1], 3); // Reverses row 1 -> {6, 5, 4}
    printf("%d\\n", m[1][0]);  // Output: 6
    return 0;
}""",
            "med_traps": [
                "Omitting the column count in `void fn(int arr[][3])` causes a compile-time error because the compiler needs `COLS` to compute row stride.",
                "`sizeof(arr)` inside a function returns pointer size (`4` or `8` bytes), NOT total array bytes.",
                "In binary search, use `mid = low + (high - low) / 2` to prevent integer overflow."
            ],
            "hard_focus": "Variable Length Arrays (VLAs in C99), pointer-to-array (`int (*p)[COLS]`) vs array-of-pointers (`int *p[ROWS]`), cache-friendly row-major traversal vs stride penalties, and strict aliasing considerations.",
            "hard_formula": "$$\\text{Column-Major}(A[i][j]) = B + ((j \\times R) + i) \\times w, \\quad \\text{Row-Major} = B + ((i \\times C) + j) \\times w$$",
            "hard_code": """#include <stdio.h>
int main() {
    int a[2][3] = {{10, 20, 30}, {40, 50, 60}};
    int (*p)[3] = a; // Pointer to an array of 3 ints
    printf("*(p+1)[0] = %d\\n", *(*(p + 1) + 2)); // Output: 60
    printf("p+1 stride = %zu bytes\\n", (size_t)((char*)(p + 1) - (char*)p)); // 3 * sizeof(int) = 12
    return 0;
}""",
            "hard_traps": [
                "`*(*(a + i) + j)` is strictly equivalent to `a[i][j]` for a contiguous 2D array, whereas `int **pp` cannot point directly to `int a[2][3]`.",
                "Modifying string literals stored in `char *s = \"VTU\"` causes UB/segfault, whereas `char s[] = \"VTU\"` allocates a writable stack copy.",
                "Row-wise iteration (`a[i][j]`) achieves spatial locality in L1 cache; column-wise traversal (`a[j][i]`) triggers cache misses on large matrices."
            ],
        },
        "kn": {
            "topic": "ಸಿ ಭಾಷೆಯಲ್ಲಿ ಅರೇಗಳು (Arrays in C)",
            "med_focus": "2D ಅರೇ ರೋ-ಮೇಜರ್ ಮೆಮೊರಿ ಲೆಕ್ಕಾಚಾರ, ಫಂಕ್ಷನ್‌ಗಳಿಗೆ 2D ಅರೇ ಕಳುಹಿಸುವುದು (`int a[][COLS]`), ಟು-ಪಾಯಿಂಟರ್ ಇನ್-ಪ್ಲೇಸ್ ರಿವರ್ಸಲ್ ಮತ್ತು ಬೈನರಿ ಸರ್ಚ್ ನಿಯಮಗಳು.",
            "med_traps": [
                "ಫಂಕ್ಷನ್ ಪ್ಯಾರಾಮೀಟರ್‌ನಲ್ಲಿ `COLS` ಗಾತ್ರವನ್ನು ನೀಡದಿದ್ದರೆ ಕಂಪೈಲ್ ದೋಷ ಉಂಟಾಗುತ್ತದೆ.",
                "ಫಂಕ್ಷನ್ ಒಳಗೆ `sizeof(arr)` ಪಾಯಿಂಟರ್ ಗಾತ್ರವನ್ನು (4 ಅಥವಾ 8 ಬೈಟ್) ಮಾತ್ರ ನೀಡುತ್ತದೆ.",
                "ಓವರ್‌ಫ್ಲೋ ತಡೆಯಲು `mid = low + (high - low) / 2` ಬಳಸಿ."
            ],
            "hard_focus": "ಪಾಯಿಂಟರ್-ಟು-ಅರೇ (`int (*p)[COLS]`) ಮತ್ತು ಅರೇ-ಆಫ್-ಪಾಯಿಂಟರ್ಸ್ (`int *p[ROWS]`) ನಡುವಿನ ವ್ಯತ್ಯಾಸ, VLA, ಮತ್ತು L1 ಕ್ಯಾಶ್ ಲೋಕ್ಯಾಲಿಟಿ.",
            "hard_traps": [
                "`int **pp` ನೇರವಾಗಿ `int a[2][3]` ಅನ್ನು ಸೂಚಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ; `int (*p)[3]` ಅಗತ್ಯವಿದೆ.",
                "`char *s = \"VTU\"` ಬದಲಾಯಿಸಲಾಗದ ಮೆಮೊರಿಯಲ್ಲಿರುತ್ತದೆ; `char s[] = \"VTU\"` ಬದಲಾಯಿಸಬಹುದು.",
                "ದೊಡ್ಡ ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ಗಳಲ್ಲಿ ರೋ-ವೈಸ್ ಟ್ರಾವರ್ಸಲ್ (`a[i][j]`) ಕ್ಯಾಶ್ ಮಿಸ್‌ಗಳನ್ನು ಕಡಿಮೆ ಮಾಡುತ್ತದೆ."
            ],
        },
        "hi": {
            "topic": "सी में एरे (Arrays in C)",
            "med_focus": "2D एरे रो-मेजर एड्रेस गणना, फ़ंक्शन में 2D एरे पास करना (`int a[][COLS]`), इन-प्लेस रिवर्सल और बाइनरी सर्च बाउंड्री नियम।",
            "med_traps": [
                "फ़ंक्शन पैरामीटर में कॉलम का आकार (`COLS`) न देने पर कंपाइल त्रुटि आती है।",
                "फ़ंक्शन के भीतर `sizeof(arr)` पूरे एरे के बजाय पॉइंटर का आकार (4 या 8 बाइट्स) लौटाता है।",
                "इंटीजर ओवरफ़्लो से बचने के लिए `mid = low + (high - low) / 2` का उपयोग करें।"
            ],
            "hard_focus": "पॉइंटर-टू-एरे (`int (*p)[COLS]`) बनाम एरे-ऑफ-पॉइंटर्स (`int *p[ROWS]`), VLA (C99), और कैश लोकैलिटी विश्लेषण।",
            "hard_traps": [
                "`int **pp` सीधे `int a[2][3]` को पॉइंट नहीं कर सकता; इसके लिए `int (*p)[3]` आवश्यक है।",
                "`char *s = \"VTU\"` रीड-ओनली मेमोरी में होता है, जबकि `char s[] = \"VTU\"` संशोधित किया जा सकता है।",
                "बड़े मैट्रिक्स में रो-वाइज ट्रैवर्सल (`a[i][j]`) कैश प्रदर्शन को काफी बेहतर बनाता है।"
            ],
        },
    },
    "Pointers and Memory": {
        "subject": "C Programming",
        "en": {
            "med_focus": "Dynamic memory allocation (`malloc`, `calloc`, `realloc`, `free`), pointer arithmetic scaling by `sizeof(*ptr)`, call-by-reference swaps, and preventing dangling pointers.",
            "med_formula": "$$(ptr + k) \\equiv \\text{addr}(ptr) + k \\times \\text{sizeof}(*ptr)$$",
            "med_code": """#include <stdio.h>
#include <stdlib.h>
int main() {
    int *p = (int*)calloc(3, sizeof(int)); // Zero-initialized: {0, 0, 0}
    if (!p) return 1;
    p[1] = 25;
    int *tmp = (int*)realloc(p, 5 * sizeof(int));
    if (tmp) p = tmp;
    printf("%d\\n", *(p + 1)); // Output: 25
    free(p);
    p = NULL; // Avoid dangling pointer
    return 0;
}""",
            "med_traps": [
                "Always assign `realloc()` result to a temporary pointer first; overwriting `p` directly leaks memory if `realloc` returns `NULL`.",
                "`calloc` zero-initializes bytes whereas `malloc` leaves garbage values.",
                "Set freed pointers to `NULL` immediately to prevent use-after-free and double-free bugs."
            ],
            "hard_focus": "Function pointers (`int (*fp)(int, int)`), `void*` generic callbacks, double pointers (`int **pp`) for modifying caller pointers, `const` qualifier placement (`const int*` vs `int * const`), and memory leak vs fragmentation diagnostics.",
            "hard_formula": "$$\\text{const int } *p \\text{ (mutable ptr, const data)} \\quad vs \\quad \\text{int } *\\text{const } p \\text{ (const ptr, mutable data)}$$",
            "hard_code": """#include <stdio.h>
int add(int a, int b) { return a + b; }
void alloc_int(int **pp, int val) {
    *pp = (int*)malloc(sizeof(int));
    if (*pp) **pp = val;
}
int main() {
    int (*op)(int, int) = add;
    int *x = NULL;
    alloc_int(&x, op(12, 8));
    printf("Value = %d\\n", *x); // Output: 20
    free(x);
    return 0;
}""",
            "hard_traps": [
                "Returning the address of a local stack variable (`return &local;`) creates a dangling pointer — always allocate on heap or pass output buffer.",
                "Dereferencing or doing pointer arithmetic on `void *` is illegal in ISO C without casting to a concrete type first.",
                "Priority traps: `*p++` increments the pointer `p` after yielding `*p`, whereas `(*p)++` increments the value pointed to by `p`."
            ],
        },
        "kn": {
            "topic": "ಪಾಯಿಂಟರ್‌ಗಳು ಮತ್ತು ಮೆಮೊರಿ (Pointers & Memory)",
            "med_focus": "`malloc`, `calloc`, `realloc`, `free` ಬಳಸಿ ಡೈನಾಮಿಕ್ ಮೆಮೊರಿ ನಿರ್ವಹಣೆ, ಪಾಯಿಂಟರ್ ಅಂಕಗಣಿತ ಮತ್ತು ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಪಾಯಿಂಟರ್ ತಡೆಗಟ್ಟುವಿಕೆ.",
            "med_traps": [
                "`realloc()` ಫಲಿತಾಂಶವನ್ನು ಮೊದಲು ತಾತ್ಕಾಲಿಕ ಪಾಯಿಂಟರ್‌ಗೆ ನಿಯೋಜಿಸಿ; ಇಲ್ಲದಿದ್ದರೆ `NULL` ಬಂದಾಗ ಮೆಮೊರಿ ಸೋರಿಕೆಯಾಗುತ್ತದೆ.",
                "`calloc` ಮೆಮೊರಿಯನ್ನು 0 ಗೆ ಸೆಟ್ ಮಾಡುತ್ತದೆ, ಆದರೆ `malloc` ಗಾರ್ಬೇಜ್ ಮೌಲ್ಯಗಳನ್ನು ಹೊಂದಿರುತ್ತದೆ.",
                "`free(p)` ಮಾಡಿದ ತಕ್ಷಣ `p = NULL` ಎಂದು ಹೊಂದಿಸಿ."
            ],
            "hard_focus": "ಫಂಕ್ಷನ್ ಪಾಯಿಂಟರ್‌ಗಳು (`int (*fp)(int, int)`), ಡಬಲ್ ಪಾಯಿಂಟರ್ (`int **pp`), `void*` ಜೆನೆರಿಕ್ ಕಾಲ್‌ಬ್ಯಾಕ್ ಮತ್ತು `const` ನಿಯಮಗಳು.",
            "hard_traps": [
                "ಲೋಕಲ್ ಸ್ಟ್ಯಾಕ್ ವೇರಿಯೇಬಲ್ ವಿಳಾಸವನ್ನು ರಿಟರ್ನ್ ಮಾಡಬೇಡಿ — ಅದು ಡ್ಯಾಂಗ್ಲಿಂಗ್ ಪಾಯಿಂಟರ್ ಆಗುತ್ತದೆ.",
                "ISO C ನಲ್ಲಿ `void*` ಮೇಲೆ ಟೈಪ್‌ಕಾಸ್ಟ್ ಮಾಡದೆ ಡೀರೆಫರೆನ್ಸ್ ಅಥವಾ ಅಂಕಗಣಿತ ಮಾಡುವಂತಿಲ್ಲ.",
                "`*p++` ಪಾಯಿಂಟರ್ ಅನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ, ಆದರೆ `(*p)++` ಮೌಲ್ಯವನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ."
            ],
        },
        "hi": {
            "topic": "पॉइंटर्स और मेमोरी (Pointers & Memory)",
            "med_focus": "`malloc`, `calloc`, `realloc`, `free` के साथ डायनामिक मेमोरी प्रबंधन, पॉइंटर अंकगणित और डैंगलिंग पॉइंटर से बचाव।",
            "med_traps": [
                "`realloc()` का परिणाम पहले एक अस्थायी पॉइंटर में रखें, वरना `NULL` मिलने पर मूल पता खो जाएगा।",
                "`calloc` मेमोरी को शून्य से प्रारंभ करता है जबकि `malloc` में गार्बेज मान होते हैं।",
                "`free(p)` के तुरंत बाद `p = NULL` सेट करें।"
            ],
            "hard_focus": "फ़ंक्शन पॉइंटर्स (`int (*fp)(int, int)`), डबल पॉइंटर (`int **pp`), `void*` कॉलबैक, तथा `const int*` बनाम `int * const`।",
            "hard_traps": [
                "लोकल स्टैक वेरिएबल का एड्रेस लौटाने से डैंगलिंग पॉइंटर बनता है।",
                "ISO C में बिना कास्ट किए `void*` को डीरेफरेंस नहीं किया जा सकता।",
                "`*p++` पॉइंटर बढ़ाता है जबकि `(*p)++` पॉइंटर द्वारा इंगित मान को बढ़ाता है।"
            ],
        },
    },
    "Functions and Recursion": {
        "subject": "C Programming",
        "en": {
            "med_focus": "Call stack activation records, tracing recursive trees (Fibonacci, GCD, Binary Search, Tower of Hanoi), and converting tail recursion into iterative loops.",
            "med_formula": "$$\\text{Hanoi Moves } M(n) = 2^n - 1, \\quad \\gcd(a, b) = \\gcd(b, a \\bmod b)$$",
            "med_code": """#include <stdio.h>
int gcd(int a, int b) {
    if (b == 0) return a;
    return gcd(b, a % b); // Tail recursion
}
int main() {
    printf("GCD(48, 18) = %d\\n", gcd(48, 18)); // Output: 6
    return 0;
}""",
            "med_traps": [
                "Missing or unreachable base cases cause stack overflow (`Segmentation fault`).",
                "Each recursive call allocates a fresh stack frame for local variables and return address; recursion depth $d$ uses $O(d)$ stack space.",
                "Function prototypes before `main()` prevent implicit `int` declaration mismatches."
            ],
            "hard_focus": "Recurrence complexity ($T(n) = 2T(n-1)+1 \\Rightarrow O(2^n)$ vs $T(n) = T(n/2)+1 \\Rightarrow O(\\log n)$), memoization / dynamic programming over overlapping subproblems, static local persistence across calls, and variadic functions (`stdarg.h`).",
            "hard_formula": "$$T_{\\text{fib}}(n) = T(n-1) + T(n-2) + O(1) \\in \\Theta(\\phi^n) \\xrightarrow{\\text{memo}} O(n)$$",
            "hard_code": """#include <stdio.h>
int fib_memo(int n, int dp[]) {
    if (n <= 1) return n;
    if (dp[n] != -1) return dp[n];
    return dp[n] = fib_memo(n - 1, dp) + fib_memo(n - 2, dp);
}
int main() {
    int dp[10];
    for (int i = 0; i < 10; i++) dp[i] = -1;
    printf("Fib(8) = %d\\n", fib_memo(8, dp)); // Output: 21 in O(n)
    return 0;
}""",
            "hard_traps": [
                "`static` local variables inside a recursive function retain ONE shared instance across all recursion frames — never use them to track per-call state unless intended.",
                "Pre-order vs post-order print placement around a recursive call completely reverses output ordering.",
                "Tail-call optimization (TCO) requires the recursive call to be the exact final operation (no `+ 1` or `* n` after returning)."
            ],
        },
        "kn": {
            "topic": "ಫಂಕ್ಷನ್‌ಗಳು ಮತ್ತು ರಿಕರ್ಶನ್ (Functions & Recursion)",
            "med_focus": "ಕಾಲ್ ಸ್ಟ್ಯಾಕ್ ಫ್ರೇಮ್‌ಗಳು, ಯೂಕ್ಲಿಡ್ GCD, ಟವರ್ ಆಫ್ ಹನೋಯಿ ($2^n - 1$) ಮತ್ತು ಟೈಲ್ ರಿಕರ್ಶನ್ ಟ್ರೇಸಿಂಗ್.",
            "med_traps": [
                "ಬೇಸ್ ಕೇಸ್ ತಪ್ಪಿದರೆ ಸ್ಟ್ಯಾಕ್ ಓವರ್‌ಫ್ಲೋ (Stack Overflow) ಉಂಟಾಗುತ್ತದೆ.",
                "ಪ್ರತಿ ರಿಕರ್ಸಿವ್ ಕರೆ $O(d)$ ಸ್ಟ್ಯಾಕ್ ಮೆಮೊರಿಯನ್ನು ಬಳಸುತ್ತದೆ.",
                "`main()` ಗಿಂತ ಮೊದಲು ಫಂಕ್ಷನ್ ಪ್ರೋಟೋಟೈಪ್ ಘೋಷಿಸಿ."
            ],
            "hard_focus": "ರಿಕರೆನ್ಸ್ ಸಂಕೀರ್ಣತೆ, ಮೆಮೊಯೈಸೇಶನ್ ಮೂಲಕ $O(2^n)$ ನಿಂದ $O(n)$ ಗೆ ಸುಧಾರಣೆ ಮತ್ತು `static` ವೇರಿಯೇಬಲ್‌ಗಳ ವರ್ತನೆ.",
            "hard_traps": [
                "`static` ಲೋಕಲ್ ವೇರಿಯೇಬಲ್ ಎಲ್ಲಾ ರಿಕರ್ಸಿವ್ ಕರೆಗಳ ನಡುವೆ ಹಂಚಲ್ಪಡುತ್ತದೆ.",
                "ರಿಕರ್ಸಿವ್ ಕರೆಯ ಮೊದಲು ಅಥವಾ ನಂತರ `printf` ಇರುವುದರಿಂದ ಔಟ್‌ಪುಟ್ ಕ್ರಮ ಬದಲಾಗುತ್ತದೆ.",
                "ಟೈಲ್-ಕಾಲ್ ಆಪ್ಟಿಮೈಸೇಶನ್‌ಗೆ ರಿಕರ್ಸಿವ್ ಕರೆ ಕೊನೆಯ ಕ್ರಿಯೆಯಾಗಿರಬೇಕು."
            ],
        },
        "hi": {
            "topic": "फ़ंक्शन और रिकर्शन (Functions & Recursion)",
            "med_focus": "कॉल स्टैक फ्रेम, यूक्लिडियन GCD, टावर ऑफ हनोई ($2^n - 1$) और टेल रिकर्शन का चरण-दर-चरण ट्रेसिंग।",
            "med_traps": [
                "बेस केस न होने पर स्टैक ओवरफ़्लो (Stack Overflow) होता है।",
                "प्रत्येक रिकर्सिव कॉल $O(d)$ स्टैक स्पेस लेता है।",
                "`main()` से पहले फ़ंक्शन प्रोटोटाइप अवश्य घोषित करें।"
            ],
            "hard_focus": "रिकरेंस कॉम्प्लेक्सिटी, मेमोइज़ेशन से $O(2^n)$ को $O(n)$ बनाना, तथा रिकर्शन में `static` वेरिएबल्स का व्यवहार।",
            "hard_traps": [
                "रिकर्सिव फ़ंक्शन में `static` वेरिएबल सभी कॉल्स के बीच साझा रहता है।",
                "रिकर्सिव कॉल से पहले या बाद में `printf` होने से आउटपुट क्रम बदल जाता है।",
                "टेल-कॉल ऑप्टिमाइज़ेशन तभी काम करता है जब रिकर्सिव कॉल बिल्कुल अंतिम ऑपरेशन हो।"
            ],
        },
    },
    "Control Flow and Loops": {
        "subject": "C Programming",
        "en": {
            "med_focus": "Nested pattern loops, `switch` fall-through mechanics, `break` vs `continue` in inner loops, and short-circuit evaluation in `&&` / `||` conditions.",
            "med_formula": "$$\\text{Iterations of } \\texttt{for(i=0; i<n; i++) for(j=0; j<i; j++)} = \\frac{n(n-1)}{2}$$",
            "med_code": """#include <stdio.h>
int main() {
    int sum = 0;
    for (int i = 1; i <= 5; i++) {
        if (i == 3) continue; // Skips i=3
        if (i == 5) break;    // Exits loop at i=5
        sum += i;             // 1 + 2 + 4 = 7
    }
    printf("Sum = %d\\n", sum);
    return 0;
}""",
            "med_traps": [
                "In a `while` loop, `continue` jumps straight to condition testing — forgetting to increment the loop counter before `continue` causes an infinite loop.",
                "Omitting `break` inside `switch` causes unintended fall-through into subsequent `case` blocks.",
                "Using assignment `if (x = 0)` instead of `if (x == 0)` evaluates to `0` (false) and silently mutates `x`."
            ],
            "hard_focus": "Dangling-else ambiguity binding rules, comma operator evaluation (`for (i=0, j=n; i<j; i++, j--)`), loop unrolling / Duff's device, and side-effect ordering inside short-circuit conditions.",
            "hard_formula": "$$\\text{Unsigned Wraparound: } \\texttt{for(unsigned i=n; i>=0; i--)} \\implies \\text{Infinite Loop!}$$",
            "hard_code": """#include <stdio.h>
int main() {
    int a = 0, b = 5;
    if (a++ && ++b) { // a++ yields 0 (false); ++b is short-circuited!
        printf("True\\n");
    }
    printf("a=%d, b=%d\\n", a, b); // Output: a=1, b=5
    return 0;
}""",
            "hard_traps": [
                "An `else` ALWAYS binds to the nearest unmatched `if` unless `{}` braces override it.",
                "Trailing semicolon `for (i = 0; i < 5; i++);` creates an empty loop body and executes the next block only once with `i = 5`.",
                "Using `unsigned int` with `i >= 0` in a decrementing loop wraps `0 - 1` to `UINT_MAX`, creating an infinite loop."
            ],
        },
        "kn": {
            "topic": "ಕಂಟ್ರೋಲ್ ಫ್ಲೋ ಮತ್ತು ಲೂಪ್‌ಗಳು (Control Flow & Loops)",
            "med_focus": "ನೆಸ್ಟೆಡ್ ಲೂಪ್‌ಗಳು, `switch` ಫಾಲ್-ಥ್ರೂ, `break` vs `continue` ಮತ್ತು `&&`/`||` ಶಾರ್ಟ್-ಸರ್ಕ್ಯೂಟ್ ಮೌಲ್ಯಮಾಪನ.",
            "med_traps": [
                "`while` ಲೂಪ್‌ನಲ್ಲಿ `continue` ಮೊದಲು ಕೌಂಟರ್ ಅಪ್‌ಡೇಟ್ ಮಾಡದಿದ್ದರೆ ಅನಂತ ಲೂಪ್ ಆಗುತ್ತದೆ.",
                "`switch` ನಲ್ಲಿ `break` ಮರೆತರೆ ಮುಂದಿನ ಕೇಸ್‌ಗಳು ರನ್ ಆಗುತ್ತವೆ.",
                "`if (x = 0)` ಎಂಬುದು ಹೋಲಿಕೆ ಅಲ್ಲ, ಅದು ನಿಯೋಜನೆ (assignment) ಆಗಿದೆ."
            ],
            "hard_focus": "ಡ್ಯಾಂಗ್ಲಿಂಗ್-ಎಲ್ಸ್ ನಿಯಮ, ಕಾಮಾ ಆಪರೇಟರ್, ಅನ್‌ಸೈನ್ಡ್ ಇಂಟಿಜರ್ ರ್ಯಾಪ್‌ಅರೌಂಡ್ ಮತ್ತು ಲೂಪ್ ಕಾಂಪ್ಲೆಕ್ಸಿಟಿ.",
            "hard_traps": [
                "`else` ಯಾವಾಗಲೂ ಹತ್ತಿರದ `if` ಗೆ ಸೇರುತ್ತದೆ.",
                "`for(...);` ಕೊನೆಯಲ್ಲಿ ಸೆಮಿಕೋಲನ್ ಇದ್ದರೆ ಲೂಪ್ ಬಾಡಿ ಖಾಲಿಯಾಗುತ್ತದೆ.",
                "`unsigned int` ನಲ್ಲಿ `i >= 0` ಶರತ್ತು ಯಾವಾಗಲೂ ಸತ್ಯವಾಗಿರುತ್ತದೆ."
            ],
        },
        "hi": {
            "topic": "कंट्रोल फ्लो और लूप्स (Control Flow & Loops)",
            "med_focus": "नेस्टेड लूप पैटर्न, `switch` फॉल-थ्रू, `break` बनाम `continue`, और `&&`/`||` शॉर्ट-सर्किट मूल्यांकन।",
            "med_traps": [
                "`while` लूप में `continue` से पहले काउंटर न बढ़ाने पर इनफ़ाइनाइट लूप बन जाता है।",
                "`switch` में `break` न लगाने से अगले केस भी चल जाते हैं।",
                "`if (x = 0)` तुलना के बजाय असाइनमेंट करता है।"
            ],
            "hard_focus": "डैंगलिंग-एल्स नियम, कॉमा ऑपरेटर, अनसाइंड रैप-अराउंड और शॉर्ट-सर्किट साइड-इफेक्ट विश्लेषण।",
            "hard_traps": [
                "`else` हमेशा निकटतम अनमैच्ड `if` से जुड़ता है।",
                "`for(...);` के अंत में सेमीकोलन खाली लूप बॉडी बना देता है।",
                "डिक्रीमेंटिंग लूप में `unsigned int i >= 0` हमेशा सत्य रहता है।"
            ],
        },
    },
    "Number Systems & Codes": {
        "subject": "Digital Electronics",
        "en": {
            "med_focus": "1's and 2's complement signed arithmetic, fractional radix conversions (binary/octal/hex), BCD addition with `+6 (0110)` correction, and Gray-to-Binary conversion.",
            "med_formula": "$$G_n = B_n, \\quad G_i = B_{i+1} \\oplus B_i, \\quad B_i = B_{i+1} \\oplus G_i$$",
            "med_code": """# BCD Addition Example: 8 + 7 = 15
#   1000 (8) + 0111 (7) = 1111 (15 > 9, invalid BCD!)
# Add +6 (0110) correction:
#   1111 + 0110 = 1 0101 -> [0001] [0101] = 15 in BCD""",
            "med_traps": [
                "In BCD addition, apply `+0110` (6) whenever the 4-bit sum exceeds `9 (1001)` OR produces an auxiliary carry.",
                "An $n$-bit 2's complement range is $[-2^{n-1}, +2^{n-1}-1]$; e.g., 8-bit covers $-128$ to $+127$.",
                "Overflow occurs in signed addition only when two numbers of the SAME sign produce a result of the OPPOSITE sign ($C_{\\text{in}} \\oplus C_{\\text{out}} = 1$ at MSB)."
            ],
            "hard_focus": "Error detection & correction using Hamming $(7,4)$ SEC codes (even/odd parity syndrome bit calculation), Excess-3 self-complementing arithmetic, and IEEE-754 single-precision floating-point representation.",
            "hard_formula": "$$2^p \\ge m + p + 1 \\quad \\text{(Hamming parity bits } p \\text{ for } m \\text{ data bits)}$$",
            "med_code_extra": "",
            "hard_code": """# Hamming(7,4) Syndrome Verification (Even Parity):
# Received 7-bit word: D7 D6 D5 P4 D3 P2 P1 = 1 0 1 0 1 0 1
# P1 checks (1,3,5,7): 1 ^ 1 ^ 1 ^ 1 = 0
# P2 checks (2,3,6,7): 0 ^ 1 ^ 0 ^ 1 = 0
# P4 checks (4,5,6,7): 0 ^ 1 ^ 0 ^ 1 = 0 -> Syndrome = 000 (No error!)""",
            "hard_traps": [
                "Hamming $(7,4)$ detects up to **2-bit** errors and corrects **1-bit** errors; parity positions are always powers of 2 ($1, 2, 4, 8\\dots$).",
                "Excess-3 is an **unweighted**, **self-complementing** code (9's complement obtained by bitwise inversion).",
                "In IEEE-754 32-bit float: 1 sign bit, 8 exponent bits (bias = 127), 23 mantissa bits."
            ],
        },
        "kn": {
            "topic": "ಸಂಖ್ಯಾ ಪದ್ಧತಿಗಳು & ಸಂಕೇತಗಳು (Number Systems & Codes)",
            "med_focus": "1's ಮತ್ತು 2's ಕಾಂಪ್ಲಿಮೆಂಟ್ ಗಣಿತ, BCD ಸಂಕಲನ (+6 ತಿದ್ದುಪಡಿ), ಮತ್ತು ಗ್ರೇ-ಟು-ಬೈನರಿ ಪರಿವರ್ತನೆ.",
            "med_traps": [
                "BCD ಮೊತ್ತವು 9 ಕ್ಕಿಂತ ಹೆಚ್ಚಾದಾಗ ಅಥವಾ ಕ್ಯಾರಿ ಬಂದಾಗ `0110` (6) ಸೇರಿಸಿ.",
                "$n$-ಬಿಟ್ 2's ಕಾಂಪ್ಲಿಮೆಂಟ್ ವ್ಯಾಪ್ತಿ $[-2^{n-1}, 2^{n-1}-1]$.",
                "MSB ನಲ್ಲಿ $C_{in} \\oplus C_{out} = 1$ ಆದಾಗ ಓವರ್‌ಫ್ಲೋ ಸಂಭವಿಸುತ್ತದೆ."
            ],
            "hard_focus": "ಹ್ಯಾಮಿಂಗ್ (7,4) ದೋಷ ಪತ್ತೆ ಮತ್ತು ತಿದ್ದುಪಡಿ ಕೋಡ್, ಎಕ್ಸೆಸ್-3 ಸೆಲ್ಫ್-ಕಾಂಪ್ಲಿಮೆಂಟಿಂಗ್ ಗುಣಲಕ್ಷಣಗಳು, ಮತ್ತು IEEE-754 ಫ್ಲೋಟಿಂಗ್ ಪಾಯಿಂಟ್.",
            "hard_traps": [
                "ಹ್ಯಾಮಿಂಗ್ ಕೋಡ್‌ನಲ್ಲಿ ಪ್ಯಾರಿಟಿ ಬಿಟ್‌ಗಳು $2^k$ ಸ್ಥಾನಗಳಲ್ಲಿ ($1, 2, 4, 8$) ಇರುತ್ತವೆ.",
                "ಎಕ್ಸೆಸ್-3 ತೂಕರಹಿತ (unweighted) ಮತ್ತು ಸ್ವಯಂ-ಪೂರಕ (self-complementing) ಕೋಡ್ ಆಗಿದೆ.",
                "IEEE-754 32-ಬಿಟ್: 1 ಸೈನ್, 8 ಎಕ್ಸ್‌ಪೋನೆಂಟ್ (bias 127), 23 ಮ್ಯಾಂಟಿಸ್ಸಾ ಬಿಟ್‌ಗಳು."
            ],
        },
        "hi": {
            "topic": "संख्या प्रणाली और कोड (Number Systems & Codes)",
            "med_focus": "1's और 2's कॉम्प्लिमेंट अंकगणित, BCD योग (+6 सुधार), तथा ग्रे-से-बाइनरी रूपांतरण।",
            "med_traps": [
                "BCD योग 9 से अधिक होने या कैरी आने पर `0110` (6) जोड़ें।",
                "$n$-बिट 2's कॉम्प्लिमेंट सीमा $[-2^{n-1}, 2^{n-1}-1]$ होती है।",
                "MSB पर $C_{in} \\oplus C_{out} = 1$ होने पर ओवरफ़्लो होता है।"
            ],
            "hard_focus": "हैमिंग $(7,4)$ त्रुटि सुधार कोड, एक्सेस-3 सेल्फ-कॉम्प्लिमेंटिंग गुण, तथा IEEE-754 सिंगल-प्रिसिजन फॉर्मेट।",
            "hard_traps": [
                "हैमिंग कोड में पैरिटी बिट्स हमेशा $2^k$ स्थान ($1, 2, 4, 8$) पर होते हैं।",
                "एक्सेस-3 एक अनवेटेड (unweighted) और सेल्फ-कॉम्प्लिमेंटिंग कोड है।",
                "IEEE-754 32-बिट फ्लोट: 1 साइन, 8 एक्सपोनेंट (बायस 127), 23 मैंटिसा बिट्स।"
            ],
        },
    },
    "Boolean Algebra & Logic Simplification": {
        "subject": "Digital Electronics",
        "en": {
            "med_focus": "4-variable Karnaugh Map (K-Map) grouping with don't-care (`X`) conditions, converting between Sum-of-Products (SOP) and Product-of-Sums (POS), and applying consensus theorem.",
            "med_formula": "$$AB + \\bar{A}C + BC = AB + \\bar{A}C \\quad (\\text{Consensus Theorem})$$",
            "med_code": """# 4-Var K-Map Simplification Example:
# F(A,B,C,D) = Sum m(0, 2, 5, 7, 8, 10, 13, 15)
# Quad 1: m(0,2,8,10) -> B'D'
# Quad 2: m(5,7,13,15) -> BD
# Minimal SOP: F = B'D' + BD = B XNOR D""",
            "med_traps": [
                "Don't-care (`X`) cells should ONLY be included in a group if they allow a larger power-of-2 group (`4`, `8`, `16`); never form a group containing only `X`s.",
                "Remember K-Map wrap-around adjacency: all 4 corners $(m_0, m_2, m_8, m_{10})$ form a valid quad.",
                "To get minimal POS from a K-Map, group the `0`s instead of `1`s and complement the resulting SOP."
            ],
            "hard_focus": "Quine-McCluskey (Tabular) minimization, Prime Implicants (PI) vs Essential Prime Implicants (EPI), Petrick's method for cyclic prime-implicant charts, and static-1 hazard elimination via redundant consensus groups.",
            "hard_formula": "$$\\text{Total Boolean Functions of } n \\text{ variables} = 2^{2^n} \\quad (n=3 \\implies 256, \\; n=4 \\implies 65536)$$",
            "hard_code": """# Quine-McCluskey EPI & Static-1 Hazard Check:
# F(A,B,C) = A*B + A'*C
# Transition B=1, C=1 while A switches 1 -> 0 can glitch (Static-1 Hazard).
# Fix: Add redundant consensus term + B*C so adjacent 1-cells remain covered.""",
            "hard_traps": [
                "An **Essential Prime Implicant (EPI)** covers at least one minterm not covered by ANY other Prime Implicant.",
                "Static-1 hazards occur in 2-level SOP when two adjacent minterms are in disjoint K-map loops; bridging them with an overlapping group removes the glitch.",
                "A function is **self-dual** iff $f(x_1,\\dots,x_n) = \\overline{f(\\bar{x}_1,\\dots,\\bar{x}_n)}$; total self-dual functions of $n$ vars = $2^{2^{n-1}}$."
            ],
        },
        "kn": {
            "topic": "ಬೂಲಿಯನ್ ಬೀಜಗಣಿತ ಮತ್ತು ಲಾಜಿಕ್ ಸರಳೀಕರಣ",
            "med_focus": "4-ವೇರಿಯೇಬಲ್ K-Map ಮತ್ತು ಡೋಂಟ್-ಕೇರ್ (`X`) ಗುಂಪುಗಾರಿಕೆ, SOP ನಿಂದ POS ಪರಿವರ್ತನೆ ಮತ್ತು ಕನ್ಸೆನ್ಸಸ್ ಪ್ರಮೇಯ.",
            "med_traps": [
                "ಡೋಂಟ್-ಕೇರ್ (`X`) ಅನ್ನು ದೊಡ್ಡ ಗುಂಪು ಮಾಡಲು ಮಾತ್ರ ಬಳಸಿ, ಕೇವಲ `X` ಗಳ ಗುಂಪು ಮಾಡಬೇಡಿ.",
                "K-Map ನ ನಾಲ್ಕು ಮೂಲೆಗಳು $(m_0, m_2, m_8, m_{10})$ ಒಂದೇ ಕ್ವಾಡ್ ಆಗುತ್ತವೆ.",
                "POS ಪಡೆಯಲು `0` ಗಳನ್ನು ಗುಂಪು ಮಾಡಿ."
            ],
            "hard_focus": "ಕ್ವೈನ್-ಮೆಕ್‌ಕ್ಲಸ್ಕಿ ಟ್ಯಾಬ್ಯುಲರ್ ವಿಧಾನ, ಎಸೆನ್ಷಿಯಲ್ ಪ್ರೈಮ್ ಇಂಪ್ಲಿಕಂಟ್ಸ್ (EPI), ಮತ್ತು ಸ್ಟ್ಯಾಟಿಕ್-1 ಹಜಾರ್ಡ್ ನಿವಾರಣೆ.",
            "hard_traps": [
                "ಬೇರೆ ಯಾವುದೇ PI ನಿಂದ ಆವರಿಸಲ್ಪಡದ ಕನಿಷ್ಠ ಒಂದು ಮಿನ್‌ಟರ್ಮ್ ಹೊಂದಿರುವ PI ಅನ್ನು EPI ಎನ್ನುತ್ತಾರೆ.",
                "K-Map ನಲ್ಲಿ ಅಕ್ಕಪಕ್ಕದ 1-ಸೆಲ್‌ಗಳನ್ನು ಹೆಚ್ಚುವರಿ ಗುಂಪಿನಿಂದ ಸೇರಿಸುವುದರಿಂದ ಸ್ಟ್ಯಾಟಿಕ್-1 ಹಜಾರ್ಡ್ ತಪ್ಪಿಸಬಹುದು.",
                "$n$ ವೇರಿಯೇಬಲ್‌ಗಳಿಂದ ಒಟ್ಟು $2^{2^n}$ ಬೂಲಿಯನ್ ಫಂಕ್ಷನ್‌ಗಳು ಸಾಧ್ಯ."
            ],
        },
        "hi": {
            "topic": "बूलियन बीजगणित और तर्क सरलीकरण",
            "med_focus": "4-वेरिएबल K-Map में डोंट-केयर (`X`) ग्रुपिंग, SOP से POS रूपांतरण और कंसेंसस प्रमेय।",
            "med_traps": [
                "डोंट-केयर (`X`) को केवल बड़ा ग्रुप बनाने के लिए शामिल करें; केवल `X` का ग्रुप न बनाएं।",
                "K-Map के चारों कोने $(m_0, m_2, m_8, m_{10})$ मिलकर एक वैध क्वाड बनाते हैं।",
                "POS निकालने के लिए `0` की ग्रुपिंग करें।"
            ],
            "hard_focus": "क्वाइन-मैकक्लस्की (Tabular) विधि, Essential Prime Implicants (EPI), और स्टैटिक-1 हैज़र्ड उन्मूलन।",
            "hard_traps": [
                "जिस Prime Implicant में कम से कम एक अनन्य minterm हो, वह Essential PI कहलाता है।",
                "दो अलग-अलग लूप के बीच ओवरलैपिंग टर्म जोड़ने से स्टैटिक-1 हैज़र्ड समाप्त होता है।",
                "$n$ वेरिएबल्स के लिए कुल बूलियन फ़ंक्शन की संख्या $2^{2^n}$ होती है।"
            ],
        },
    },
    "Logic Gates & Universal Realization": {
        "subject": "Digital Electronics",
        "en": {
            "med_focus": "Minimum NAND-only and NOR-only realizations for SOP/POS expressions, XOR/XNOR gate equivalences, and AOI (AND-OR-Invert) conversion rules.",
            "med_formula": "$$\\text{NAND counts: } \\text{NOT}=1, \\; \\text{AND}=2, \\; \\text{OR}=3, \\; \\text{XOR}=4, \\; \\text{XNOR}=5$$",
            "med_code": """# Minimum 2-Input NAND Gates for XOR (A ^ B):
# Step 1: N1 = NAND(A, B)
# Step 2: N2 = NAND(A, N1)
# Step 3: N3 = NAND(B, N1)
# Step 4: Y  = NAND(N2, N3) -> Total = 4 NAND gates!""",
            "med_traps": [
                "Minimum 2-input **NAND** gates for XOR = **4**, XNOR = **5**; symmetrically, minimum **NOR** gates for XNOR = **4**, XOR = **5**.",
                "To convert a 2-level **SOP** circuit directly to NAND-NAND, replace all AND and OR gates with NAND gates (inverting single literals).",
                "To convert a 2-level **POS** circuit directly to NOR-NOR, replace all OR and AND gates with NOR gates."
            ],
            "hard_focus": "Positive vs Negative logic duality (positive AND = negative OR), TTL/CMOS propagation delay & noise margin analysis, fan-out loading limits, and multi-input odd/even parity XOR/XNOR chains.",
            "hard_formula": "$$\\text{Odd-input XOR} \\equiv \\text{Odd-input XNOR? NO: } \\text{3-input XOR} = \\text{Odd parity}, \\quad \\text{Even inputs: XOR} = \\overline{\\text{XNOR}}$$",
            "hard_code": """# Multi-input XOR vs XNOR Parity Check:
# For N = 3 inputs (odd number of variables):
# A ^ B ^ C == ~(A ^ B ^ C)'? Wait:
# A XNOR B XNOR C = (A ~^ B) ~^ C = A ^ B ^ C (SAME as 3-input XOR!)
# Rule: For ODD N, N-input XOR == N-input XNOR (coincidence != equivalence for N>=3).""",
            "hard_traps": [
                "**Critical Exam Trap:** For an **odd** number of inputs ($n=3, 5,\\dots$), an $n$-input XOR gate has the EXACT SAME truth table as an $n$-input XNOR gate!",
                "Propagation delay accumulates along the **longest (critical) path** from input to output, limiting maximum clock frequency $f_{\\max} \\le 1/t_{\\text{pd,crit}}$.",
                "Floating TTL inputs typically float HIGH (`1`), whereas floating CMOS inputs cause erratic oscillation and high static current."
            ],
        },
        "kn": {
            "topic": "ಲಾಜಿಕ್ ಗೇಟ್‌ಗಳು ಮತ್ತು ಯುನಿವರ್ಸಲ್ ರಿಯಲೈಸೇಶನ್",
            "med_focus": "NAND-only ಮತ್ತು NOR-only ಸರ್ಕ್ಯೂಟ್ ರಚನೆ, XOR (4 NAND) ಹಾಗೂ XNOR (4 NOR) ಕನಿಷ್ಠ ಗೇಟ್ ಎಣಿಕೆ ಮತ್ತು SOP/POS ಪರಿವರ್ತನೆ.",
            "med_traps": [
                "XOR ಗೆ ಕನಿಷ್ಠ 4 NAND ಗೇಟ್‌ಗಳು ಮತ್ತು 5 NOR ಗೇಟ್‌ಗಳು ಬೇಕಾಗುತ್ತವೆ.",
                "SOP ಅನ್ನು ನೇರವಾಗಿ NAND-NAND ಗೆ, ಮತ್ತು POS ಅನ್ನು NOR-NOR ಗೆ ಪರಿವರ್ತಿಸಬಹುದು.",
                "ಒಂದೇ ಇನ್‌ಪುಟ್ ಹೊಂದಿರುವ NAND/NOR ಗೇಟ್ NOT ಗೇಟ್ ಆಗಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ."
            ],
            "hard_focus": "ಪಾಸಿಟಿವ್ vs ನೆಗೆಟಿವ್ ಲಾಜಿಕ್, ಬೆಸ (odd) ಸಂಖ್ಯೆಯ ಇನ್‌ಪುಟ್‌ಗಳಲ್ಲಿ XOR = XNOR ನಿಯಮ, ಮತ್ತು ಪ್ರೊಪಗೇಶನ್ ಡಿಲೇ / ಫ್ಯಾನ್-ಔಟ್.",
            "hard_traps": [
                "**ಪ್ರಮುಖ ಪರೀಕ್ಷಾ ಟ್ರ್ಯಾಪ್:** ಬೆಸ ಸಂಖ್ಯೆಯ ಇನ್‌ಪುಟ್‌ಗಳಿಗೆ (ಉದಾ: 3-input), XOR ಮತ್ತು XNOR ಒಂದೇ ಟ್ರುತ್ ಟೇಬಲ್ ನೀಡುತ್ತವೆ!",
                "CMOS ನಲ್ಲಿ ಫ್ಲೋಟಿಂಗ್ ಇನ್‌ಪುಟ್‌ಗಳು ಅನಿಶ್ಚಿತ ದೋಷಗಳಿಗೆ ಕಾರಣವಾಗುತ್ತವೆ.",
                "ಕ್ರಿಟಿಕಲ್ ಪಾತ್ ವಿಳಂಬವು ಗರಿಷ್ಠ ಕ್ಲಾಕ್ ವೇಗವನ್ನು ನಿರ್ಧರಿಸುತ್ತದೆ."
            ],
        },
        "hi": {
            "topic": "लॉजिक गेट्स और सार्वभौमिक अहसास",
            "med_focus": "NAND-केवल और NOR-केवल सर्किट निर्माण, XOR (4 NAND) व XNOR (4 NOR) न्यूनतम गेट संख्या तथा SOP/POS रूपांतरण।",
            "med_traps": [
                "XOR बनाने के लिए न्यूनतम 4 NAND गेट और 5 NOR गेट लगते हैं।",
                "2-लेवल SOP को सीधे NAND-NAND और POS को NOR-NOR में बदला जा सकता है।",
                "शॉर्ट किए गए इनपुट वाला NAND/NOR गेट NOT (इनवर्टर) की तरह काम करता है।"
            ],
            "hard_focus": "पॉज़िटिव बनाम नेगेटिव लॉजिक ड्यूएलिटी, विषम (odd) इनपुट्स के लिए XOR = XNOR नियम, तथा प्रोपेगेशन डिले और फैन-आउट।",
            "hard_traps": [
                "**महत्वपूर्ण परीक्षा ट्रैप:** विषम इनपुट संख्या ($n=3, 5$) के लिए $n$-इनपुट XOR और XNOR का आउटपुट समान होता है!",
                "CMOS में फ्लोटिंग इनपुट अनिश्चित स्विचिंग और अधिक करंट का कारण बनते हैं।",
                "क्रिटिकल पाथ डिले अधिकतम क्लॉक फ़्रीक्वेंसी को सीमित करता है।"
            ],
        },
    },
    "Combinational Logic Circuits": {
        "subject": "Digital Electronics",
        "en": {
            "med_focus": "Implementing arbitrary $n$-variable Boolean functions using $2^{n-1}:1$ Multiplexers, $3:8$ Decoder + OR realization, Half/Full Adder carry propagation, and 4-bit Magnitude Comparators.",
            "med_formula": "$$S = A \\oplus B \\oplus C_{\\text{in}}, \\quad C_{\\text{out}} = AB + C_{\\text{in}}(A \\oplus B)$$",
            "med_code": """# Implementing F(A,B,C) = Sum m(1, 3, 5, 6) using a 4:1 MUX (Select: A, B):
# I0 (A=0,B=0 -> m0,m1): m1=1, m0=0 -> C
# I1 (A=0,B=1 -> m2,m3): m3=1, m2=0 -> C
# I2 (A=1,B=0 -> m4,m5): m5=1, m4=0 -> C
# I3 (A=1,B=1 -> m6,m7): m6=1, m7=0 -> C'""",
            "med_traps": [
                "A Full Adder requires **2 Half Adders + 1 OR gate** (2 XOR, 2 AND, 1 OR).",
                "To build a $16:1$ MUX using $4:1$ MUXes, you need $4 + 1 = 5$ four-to-one MUXes.",
                "Active-low output Decoders (e.g., `74LS138`) require an external **NAND** gate (instead of OR) to realize SOP functions."
            ],
            "hard_focus": "Carry Look-Ahead Adder (CLA) generate/propagate equations ($G_i = A_i B_i, \\; P_i = A_i \\oplus B_i$), BCD Adder design, Priority Encoder masking, and glitch-free Decoder/MUX cascading.",
            "hard_formula": "$$C_{i+1} = G_i + P_i C_i \\implies C_3 = G_2 + P_2 G_1 + P_2 P_1 G_0 + P_2 P_1 P_0 C_0$$",
            "hard_code": """# 4-bit Ripple Carry vs Carry Look-Ahead Delay:
# Ripple Carry Adder worst-case delay = 2*N gate delays (linear O(N))
# Carry Look-Ahead Adder produces C1..C4 in constant O(1) = 2-level SOP delay!""",
            "hard_traps": [
                "In a 4-bit Ripple Carry Adder, delay grows linearly ($O(n)$); Carry Look-Ahead reduces carry computation to constant 2-level gate delay regardless of bit width.",
                "In a **Priority Encoder** (`8:3`), if both `D5` and `D2` are `1`, the output strictly encodes `5 (101)` — lower-priority inputs are don't-cares.",
                "A $2^n:1$ MUX can implement ANY $(n+1)$-variable Boolean function with at most 1 inverter."
            ],
        },
        "kn": {
            "topic": "ಕಾಂಬಿನೇಶನಲ್ ಲಾಜಿಕ್ ಸರ್ಕ್ಯೂಟ್‌ಗಳು",
            "med_focus": "4:1 MUX ಬಳಸಿ 3-ವೇರಿಯೇಬಲ್ ಫಂಕ್ಷನ್ ರಚನೆ, 3:8 ಡಿಕೋಡರ್, ಹಾಫ್/ಫುಲ್ ಆಡರ್ (2 HA + 1 OR) ಮತ್ತು ಮ್ಯಾಗ್ನಿಟ್ಯೂಡ್ ಕಂಪ್ಯಾರೇಟರ್.",
            "med_traps": [
                "ಫುಲ್ ಆಡರ್ = 2 ಹಾಫ್ ಆಡರ್‌ಗಳು + 1 OR ಗೇಟ್.",
                "16:1 MUX ತಯಾರಿಸಲು ಐದು 4:1 MUX ಗಳು ಬೇಕು (4 + 1 = 5).",
                "ಆಕ್ಟಿವ್-ಲೋ ಡಿಕೋಡರ್ ಬಳಸುವಾಗ SOP ಗಾಗಿ NAND ಗೇಟ್ ಬಳಸಿ."
            ],
            "hard_focus": "ಕ್ಯಾರಿ ಲುಕ್-ಅಹೆಡ್ ಆಡರ್ ($G_i, P_i$), BCD ಆಡರ್ ವಿನ್ಯಾಸ ಮತ್ತು ಪ್ರಿಯಾರಿಟಿ ಎನ್‌ಕೋಡರ್.",
            "hard_traps": [
                "ರಿಪಲ್ ಕ್ಯಾರಿ ಆಡರ್ ವಿಳಂಬವು ಬಿಟ್ ಸಂಖ್ಯೆಗೆ ಅನುಗುಣವಾಗಿ ರೇಖೀಯವಾಗಿ ಹೆಚ್ಚಾಗುತ್ತದೆ; CLA ನಲ್ಲಿ ಸ್ಥಿರ (O(1)) ವಿಳಂಬವಿರುತ್ತದೆ.",
                "ಪ್ರಿಯಾರಿಟಿ ಎನ್‌ಕೋಡರ್‌ನಲ್ಲಿ ಅತ್ಯುನ್ನತ ಸಕ್ರಿಯ ಇನ್‌ಪುಟ್ ಮಾತ್ರ ಔಟ್‌ಪುಟ್ ಅನ್ನು ನಿರ್ಧರಿಸುತ್ತದೆ.",
                "$2^n:1$ MUX ಯಾವುದೇ $(n+1)$-ವೇರಿಯೇಬಲ್ ಫಂಕ್ಷನ್ ಅನ್ನು ಕಾರ್ಯಗತಗೊಳಿಸಬಲ್ಲದು."
            ],
        },
        "hi": {
            "topic": "संयोजन तर्क सर्किट (Combinational Logic Circuits)",
            "med_focus": "4:1 MUX से 3-वेरिएबल फ़ंक्शन, 3:8 डिकोडर, हाफ/फुल एडर (2 HA + 1 OR) और मैग्नीट्यूड कम्पैरेटर।",
            "med_traps": [
                "एक फुल एडर बनाने में 2 हाफ एडर + 1 OR गेट लगते हैं।",
                "4:1 MUX से 16:1 MUX बनाने में कुल $4 + 1 = 5$ MUX लगते हैं।",
                "एक्टिव-लो डिकोडर के साथ SOP बनाने के लिए बाहर NAND गेट का उपयोग करें।"
            ],
            "hard_focus": "कैरी लुक-अहेड एडर ($G_i, P_i$), BCD एडर डिज़ाइन, तथा प्रायोरिटी एनकोडर मास्किंग।",
            "hard_traps": [
                "रिपल कैरी एडर का डिले $O(n)$ होता है, जबकि CLA सभी कैरी को स्थिर 2-लेवल डिले में उत्पन्न करता है।",
                "प्रायोरिटी एनकोडर में उच्चतम सक्रिय इनपुट ही आउटपुट तय करता है।",
                "$2^n:1$ MUX किसी भी $(n+1)$-वेरिएबल बूलियन फ़ंक्शन को लागू कर सकता है।"
            ],
        },
    },
    "Matrices & Linear Systems": {
        "subject": "Engineering Mathematics",
        "en": {
            "med_focus": "Echelon form rank computation, Rouché-Capelli consistency conditions ($\\text{rank}(A) = \\text{rank}([A|B])$), Gauss-Jordan inverse, and $2 \\times 2$ / $3 \\times 3$ Eigenvalues via characteristic polynomial $|A - \\lambda I| = 0$.",
            "med_formula": "$$\\sum \\lambda_i = \\text{tr}(A), \\quad \\prod \\lambda_i = \\det(A), \\quad \\text{Consistent iff } \\rho(A) = \\rho([A|B])$$",
            "med_code": """# Rank & Consistency Quick Check for AX = B (3 unknowns):
# 1. If rho(A) == rho([A|B]) == 3 -> Unique solution (Consistent)
# 2. If rho(A) == rho([A|B]) <  3 -> Infinite solutions (r free parameters = 3 - rho)
# 3. If rho(A) != rho([A|B])      -> No solution (Inconsistent)""",
            "med_traps": [
                "Sum of eigenvalues ALWAYS equals the **trace** (sum of main diagonal), and product equals the **determinant**.",
                "For homogeneous systems $AX = 0$, $X=0$ is always a solution; non-trivial solutions exist iff $\\det(A) = 0$ (i.e., $\\rho(A) < n$).",
                "Elementary row operations NEVER change the rank of a matrix, though swapping rows flips the sign of $\\det(A)$."
            ],
            "hard_focus": "Cayley-Hamilton theorem for computing $A^{-1}$ and higher matrix powers $A^k$, Orthogonal & Hermitian matrix eigenvalue properties, Diagonalization $P^{-1}AP = D$, and Linearly Independent eigenvectors.",
            "hard_formula": "$$\\lambda^2 - \\text{tr}(A)\\lambda + \\det(A) = 0 \\implies A^2 - \\text{tr}(A)A + \\det(A)I = 0$$",
            "hard_code": """# Cayley-Hamilton Matrix Power Example:
# Let A satisfy lambda^2 - 5*lambda + 6 = 0
# Then A^2 = 5A - 6I, and A^(-1) = (1/6)*(5I - A)
# Even A^3 = 5(5A - 6I) - 6A = 19A - 30I without full matrix multiplication!""",
            "hard_traps": [
                "Real **symmetric** ($A = A^T$) and **Hermitian** matrices ALWAYS have purely **real** eigenvalues and orthogonal eigenvectors for distinct $\\lambda$.",
                "**Skew-symmetric** real matrices have eigenvalues that are either **zero** or **purely imaginary**.",
                "If $A$ has eigenvalue $\\lambda$, then $A^k$ has eigenvalue $\\lambda^k$, $A^{-1}$ has $1/\\lambda$, and $\\text{adj}(A)$ has $\\det(A)/\\lambda$."
            ],
        },
        "kn": {
            "topic": "ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ಗಳು & ರೇಖೀಯ ವ್ಯವಸ್ಥೆಗಳು",
            "med_focus": "ಎಚೆಲಾನ್ ರೂಪದಲ್ಲಿ ರ‍್ಯಾಂಕ್, ರೌಚೆ-ಕ್ಯಾಪೆಲ್ಲಿ ಸ್ಥಿರತೆ ನಿಯಮ ($\\rho(A) = \\rho([A|B])$), ಮತ್ತು ಐಗೆನ್ ಮೌಲ್ಯಗಳ ಮೊತ್ತ/ಗುಣಲಬ್ಧ.",
            "med_traps": [
                "ಐಗೆನ್ ಮೌಲ್ಯಗಳ ಮೊತ್ತ = ಟ್ರೇಸ್ (Trace), ಗುಣಲಬ್ಧ = ಡಿಟರ್ಮಿನಂಟ್.",
                "$\\rho(A) \\ne \\rho([A|B])$ ಆದರೆ ಯಾವುದೇ ಪರಿಹಾರವಿರುವುದಿಲ್ಲ.",
                "$AX = 0$ ನಲ್ಲಿ ಅಶೂನ್ಯ ಪರಿಹಾರಗಳಿಗೆ $\\det(A) = 0$ ಆಗಿರಬೇಕು."
            ],
            "hard_focus": "ಕೇಲಿ-ಹ್ಯಾಮಿಲ್ಟನ್ ಪ್ರಮೇಯ ($A^{-1}, A^k$), ಸಿಮೆಟ್ರಿಕ್/ಸ್ಕ್ಯೂ-ಸಿಮೆಟ್ರಿಕ್ ಐಗೆನ್ ಗುಣಲಕ್ಷಣಗಳು ಮತ್ತು ಡಯಾಗೊನಲೈಸೇಶನ್.",
            "hard_traps": [
                "ಸಿಮೆಟ್ರಿಕ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ನ ಐಗೆನ್ ಮೌಲ್ಯಗಳು ಯಾವಾಗಲೂ ವಾಸ್ತವ (real) ಆಗಿರುತ್ತವೆ.",
                "ಸ್ಕ್ಯೂ-ಸಿಮೆಟ್ರಿಕ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ನ ಐಗೆನ್ ಮೌಲ್ಯಗಳು ಶೂನ್ಯ ಅಥವಾ ಶುದ್ಧ ಕಾಲ್ಪನಿಕ (imaginary).",
                "$A$ ನ ಐಗೆನ್ ಮೌಲ್ಯ $\\lambda$ ಆದರೆ, $A^k$ ಗೆ $\\lambda^k$ ಮತ್ತು $A^{-1}$ ಗೆ $1/\\lambda$."
            ],
        },
        "hi": {
            "topic": "मैट्रिसेस और रैखिक प्रणाली",
            "med_focus": "इशेलॉन रूप द्वारा रैंक, रूचे-कैपेली संगति नियम ($\\rho(A) = \\rho([A|B])$), तथा ट्रेस/डिटरमिनेंट से आइगेन मान।",
            "med_traps": [
                "आइगेन मानों का योग = ट्रेस (मुख्य विकर्ण का योग), और गुणनफल = डिटरमिनेंट।",
                "$\\rho(A) \\ne \\rho([A|B])$ होने पर निकाय असंगत (कोई हल नहीं) होता है।",
                "$AX = 0$ के गैर-शून्य हल के लिए $\\det(A) = 0$ आवश्यक है।"
            ],
            "hard_focus": "केली-हैमिल्टन प्रमेय ($A^{-1}$ व $A^k$), सममित/विषम-सममित आइगेन गुण, तथा डायगोनलाइज़ेशन $P^{-1}AP = D$।",
            "hard_traps": [
                "वास्तविक सममित (Symmetric) और हर्मिटियन मैट्रिक्स के आइगेन मान हमेशा वास्तविक होते हैं।",
                "विषम-सममित मैट्रिक्स के आइगेन मान शून्य या शुद्ध काल्पनिक होते हैं।",
                "यदि $A$ का आइगेन मान $\\lambda$ है, तो $A^k$ का $\\lambda^k$ और $A^{-1}$ का $1/\\lambda$ होगा।"
            ],
        },
    },
    "Differential Calculus": {
        "subject": "Engineering Mathematics",
        "en": {
            "med_focus": "Rolle's & Lagrange Mean Value Theorems (LMVT), L'Hôpital's rule for $0/0$ and $\\infty/\\infty$ forms, Partial Derivatives ($\\partial u/\\partial x$), and Euler's Theorem for homogeneous functions.",
            "med_formula": "$$x\\frac{\\partial u}{\\partial x} + y\\frac{\\partial u}{\\partial y} = n\\,u \\quad (\\text{Euler's Theorem for degree } n)$$",
            "med_code": """# L'Hopital Limit Example: lim_{x->0} (sin(x) - x) / x^3
# Form: 0/0 -> Differentiate top & bottom 3 times:
# 1st: (cos x - 1) / 3x^2  (0/0)
# 2nd: (-sin x) / 6x       (0/0)
# 3rd: (-cos x) / 6  at x=0 -> -1/6""",
            "med_traps": [
                "Before applying L'Hôpital's rule, ALWAYS verify the limit is $0/0$ or $\\infty/\\infty$; convert $0\\cdot\\infty$ or $1^\\infty$ using $\\ln$ first.",
                "In Euler's theorem, if $u = \\sin^{-1}(\\dots)$ is NOT homogeneous directly, apply $\\sin(u)$ which IS homogeneous of degree $n$ and use $n\\tan u$!",
                "At a local extremum where $f'(c) = 0$, $f''(c) < 0$ is a **maximum** and $f''(c) > 0$ is a **minimum**."
            ],
            "hard_focus": "Maclaurin/Taylor series expansions, Jacobians ($J = \\partial(u,v)/\\partial(x,y)$) with $J \\cdot J' = 1$, Maxima/Minima of 2-variable functions ($rt - s^2 > 0$), and Radius of Curvature ($\\rho$).",
            "hard_formula": "$$\\rho = \\frac{(1 + y_1^2)^{3/2}}{|y_2|}, \\qquad rt - s^2 > 0 \\text{ & } r < 0 \\implies \\text{Local Max}$$",
            "hard_code": """# 2-Variable Extrema Second Derivative Test (r=f_xx, s=f_xy, t=f_yy):
# 1. Solve f_x = 0 and f_y = 0 for stationary points.
# 2. If rt - s^2 > 0 and r > 0 -> Local Minimum
# 3. If rt - s^2 > 0 and r < 0 -> Local Maximum
# 4. If rt - s^2 < 0           -> Saddle Point (neither max nor min)
# 5. If rt - s^2 == 0          -> Test inconclusive""",
            "hard_traps": [
                "If $J(u,v) = 0$ identically, $u$ and $v$ are **functionally dependent**!",
                "Never drop the $3/2$ power in Radius of Curvature $\\rho = (1 + y_1^2)^{3/2} / y_2$.",
                "For $1^\\infty$ limits like $\\lim_{x\\to 0}(1 + ax)^{b/x}$, the exact shortcut is $e^{ab}$."
            ],
        },
        "kn": {
            "topic": "ಡಿಫರೆನ್ಷಿಯಲ್ ಕಲನಶಾಸ್ತ್ರ (Differential Calculus)",
            "med_focus": "ರೋಲ್ಸ್ ಮತ್ತು LMVT ಪ್ರಮೇಯಗಳು, L'Hôpital ನಿಯಮ ($0/0, \\infty/\\infty$), ಆಂಶಿಕ ವ್ಯುತ್ಪನ್ನಗಳು ಮತ್ತು ಯೂಲರ್ ಪ್ರಮೇಯ.",
            "med_traps": [
                "L'Hôpital ನಿಯಮದ ಮೊದಲು $0/0$ ಅಥವಾ $\\infty/\\infty$ ರೂಪವನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
                "$u = \\sin^{-1}(f(x,y))$ ಆಗಿದ್ದರೆ ಯೂಲರ್ ಪ್ರಮೇಯದ ಫಲಿತಾಂಶ $n\\tan u$ ಆಗುತ್ತದೆ.",
                "$f''(c) < 0$ ಎಂದರೆ ಗರಿಷ್ಠ (Maximum) ಮತ್ತು $f''(c) > 0$ ಎಂದರೆ ಕನಿಷ್ಠ (Minimum)."
            ],
            "hard_focus": "ಟೇಲರ್/ಮೆಕ್ಲಾರಿನ್ ಶ್ರೇಣಿ, ಜಾಕೋಬಿಯನ್ ($J \\cdot J' = 1$), ಎರಡು ವೇರಿಯೇಬಲ್‌ಗಳ ಮ್ಯಾಕ್ಸಿಮಾ/ಮಿನಿಮಾ ($rt - s^2$) ಮತ್ತು ವಕ್ರತೆಯ ತ್ರಿಜ್ಯ ($\\rho$).",
            "hard_traps": [
                "$J = 0$ ಆದರೆ ಫಂಕ್ಷನ್‌ಗಳು ಪರಸ್ಪರ ಅವಲಂಬಿತವಾಗಿವೆ (Functionally Dependent).",
                "$rt - s^2 < 0$ ಆದರೆ ಆ ಬಿಂದುವನ್ನು ಸ್ಯಾಡಲ್ ಪಾಯಿಂಟ್ (Saddle Point) ಎನ್ನುತ್ತಾರೆ.",
                "$\\rho = (1 + y_1^2)^{3/2}/|y_2|$ ನಲ್ಲಿ $3/2$ ಘಾತವನ್ನು ಮರೆಯಬೇಡಿ."
            ],
        },
        "hi": {
            "topic": "अवकलन गणित (Differential Calculus)",
            "med_focus": "रोले व लग्रांज मध्यमान प्रमेय, L'Hôpital नियम ($0/0, \\infty/\\infty$), आंशिक अवकलन और समघात फलनों हेतु यूलर प्रमेय।",
            "med_traps": [
                "L'Hôpital नियम लगाने से पहले हमेशा $0/0$ या $\\infty/\\infty$ रूप की पुष्टि करें।",
                "यदि $u = \\sin^{-1}(f)$ है तो यूलर प्रमेय से मान $n\\tan u$ प्राप्त होता है।",
                "$f''(c) < 0$ होने पर उच्चिष्ठ (Maximum) और $f''(c) > 0$ होने पर निम्निष्ठ (Minimum) होता है।"
            ],
            "hard_focus": "टेलर/मैक्लॉरिन श्रेणी, जैकोबियन ($J \\cdot J' = 1$), 2-चर उच्चिष्ठ/निम्निष्ठ ($rt - s^2$) तथा वक्रता त्रिज्या ($\\rho$)।",
            "hard_traps": [
                "यदि $J = 0$ हो, तो फलन परस्पर आश्रित (Functionally Dependent) होते हैं।",
                "$rt - s^2 < 0$ होने पर वह बिंदु सैडल पॉइंट (Saddle Point) कहलाता है।",
                "$\\rho = (1 + y_1^2)^{3/2}/|y_2|$ में $3/2$ घात का ध्यान रखें।"
            ],
        },
    },
    "Integral Calculus": {
        "subject": "Engineering Mathematics",
        "en": {
            "med_focus": "Definite integral properties (King's property $\\int_0^a f(x)dx = \\int_0^a f(a-x)dx$), Integration by Parts (ILATE), and Wallis' reduction formulas for $\\int_0^{\\pi/2} \\sin^n x\\,dx$.",
            "med_formula": "$$\\int_0^{\\pi/2} \\sin^n x\\,dx = \\begin{cases} \\frac{n-1}{n}\\frac{n-3}{n-2}\\cdots\\frac{1}{2}\\cdot\\frac{\\pi}{2} & n \\text{ even} \\\\ \\frac{n-1}{n}\\frac{n-3}{n-2}\\cdots\\frac{2}{3} & n \\text{ odd} \\end{cases}$$",
            "med_code": """# King's Property Fast Solution:
# Evaluate I = integral_0^(pi/2) [ sqrt(sin x) / (sqrt(sin x) + sqrt(cos x)) ] dx
# Replace x -> pi/2 - x: sin becomes cos, cos becomes sin.
# Adding I + I = integral_0^(pi/2) 1 dx = pi/2  =>  I = pi / 4 !""",
            "med_traps": [
                "For symmetric limits $[-a, a]$: if $f(-x) = -f(x)$ (odd), the integral is immediately `0`!",
                "Never forget the extra $\\pi/2$ factor at the end of Wallis' reduction formula when $n$ is **even**.",
                "Use `ILATE` (Inverse, Log, Algebraic, Trig, Exponential) to select $u$ cleanly in Integration by Parts."
            ],
            "hard_focus": "Double & Triple Integrals, Changing the Order of Integration, Polar transformation ($dx\\,dy = r\\,dr\\,d\\theta$), and Beta/Gamma functions ($\\Gamma(1/2) = \\sqrt{\\pi}$, $B(m,n) = \\frac{\\Gamma(m)\\Gamma(n)}{\\Gamma(m+n)}$).",
            "hard_formula": "$$\\int_0^{\\pi/2} \\sin^p\\theta\\cos^q\\theta\\,d\\theta = \\frac{\\Gamma\\left(\\frac{p+1}{2}\\right)\\Gamma\\left(\\frac{q+1}{2}\\right)}{2\\Gamma\\left(\\frac{p+q+2}{2}\\right)}$$",
            "hard_code": """# Gaussian Integral via Polar Double Integral + Gamma:
# I = integral_0^inf exp(-x^2) dx
# Substitute t = x^2 => dt = 2x dx => I = (1/2) * Gamma(1/2) = sqrt(pi)/2""",
            "hard_traps": [
                "When switching to polar coordinates in double integrals, ALWAYS multiply by the Jacobian **$r$**: $dx\\,dy \\to r\\,dr\\,d\\theta$.",
                "In changing the order of integration $\\int\\int f(x,y)\\,dx\\,dy$, sketch the region first before swapping limits!",
                "$\\Gamma(n) = (n-1)!$ for positive integers, and $\\Gamma(n+1) = n\\Gamma(n)$ for fractions."
            ],
        },
        "kn": {
            "topic": "ಇಂಟಿಗ್ರಲ್ ಕಲನಶಾಸ್ತ್ರ (Integral Calculus)",
            "med_focus": "ನಿರ್ದಿಷ್ಟ ಅನುಕಲನ ಗುಣಲಕ್ಷಣಗಳು (ಕಿಂಗ್ಸ್ ನಿಯಮ $\\int_0^a f(a-x)dx$), ILATE ಬೈ-ಪಾರ್ಟ್ಸ್ ಮತ್ತು ವಾಲಿಸ್ ರಿಡಕ್ಷನ್ ಸೂತ್ರ.",
            "med_traps": [
                "$[-a, a]$ ಮಿತಿಯಲ್ಲಿ ಬೆಸ (odd) ಫಂಕ್ಷನ್ ಅನುಕಲನ ಯಾವಾಗಲೂ `0` ಆಗಿರುತ್ತದೆ.",
                "ವಾಲಿಸ್ ಸೂತ್ರದಲ್ಲಿ $n$ ಸಮ (even) ಸಂಖ್ಯೆಯಾದಾಗ ಕೊನೆಯಲ್ಲಿ $\\pi/2$ ಗುಣಿಸಲು ಮರೆಯಬೇಡಿ.",
                "ILATE ಕ್ರಮದಂತೆ ಮೊದಲ ಫಂಕ್ಷನ್ ಆಯ್ಕೆಮಾಡಿ."
            ],
            "hard_focus": "ಡಬಲ್ ಮತ್ತು ಟ್ರಿಪಲ್ ಇಂಟಿಗ್ರಲ್‌ಗಳು, ಅನುಕಲನ ಕ್ರಮ ಬದಲಾವಣೆ, ಪೋಲಾರ್ ರೂಪಾಂತರ ($r\\,dr\\,d\\theta$) ಮತ್ತು ಬೀಟಾ/ಗಾಮಾ ಫಂಕ್ಷನ್‌ಗಳು.",
            "hard_traps": [
                "ಪೋಲಾರ್ ರೂಪಾಂತರದಲ್ಲಿ $dx\\,dy = r\\,dr\\,d\\theta$ (ಜಾಕೋಬಿಯನ್ $r$ ಅನ್ನು ಮರೆಯಬೇಡಿ).",
                "ಕ್ರಮ ಬದಲಾಯಿಸುವ ಮೊದಲು ಪ್ರದೇಶದ ಚಿತ್ರವನ್ನು (sketch) ರಚಿಸಿ.",
                "$\\Gamma(1/2) = \\sqrt{\\pi}$ ಮತ್ತು $\\Gamma(n) = (n-1)!$."
            ],
        },
        "hi": {
            "topic": "समाकलन गणित (Integral Calculus)",
            "med_focus": "निश्चित समाकलन गुण (किंग प्रॉपर्टी $\\int_0^a f(a-x)dx$), ILATE द्वारा खंडशः समाकलन, और वॉलिस रिडक्शन सूत्र।",
            "med_traps": [
                "$[-a, a]$ सीमा में विषम (odd) फलन का समाकलन हमेशा `0` होता है।",
                "वॉलिस सूत्र में सम $n$ के लिए अंत में $\\pi/2$ से गुणा करना न भूलें।",
                "खंडशः समाकलन में ILATE नियम से पहला फलन चुनें।"
            ],
            "hard_focus": "द्वि व त्रि समाकलन, समाकलन का क्रम बदलना, ध्रुवीय रूपांतरण ($r\\,dr\\,d\\theta$) और बीटा/गामा फलन ($\\Gamma(1/2)=\\sqrt{\\pi}$)।",
            "hard_traps": [
                "ध्रुवीय रूपांतरण में $dx\\,dy = r\\,dr\\,d\\theta$ (जैकॉबियन $r$) अवश्य लगाएं।",
                "क्रम बदलने से पहले क्षेत्र का चित्र बनाकर नई सीमाएं निकालें।",
                "$\\Gamma(n+1) = n\\Gamma(n)$ और $\\Gamma(1/2) = \\sqrt{\\pi}$।"
            ],
        },
    },
    "Ohm's & Kirchhoff's Laws": {
        "subject": "Basic Circuit Analysis",
        "en": {
            "med_focus": "Sign conventions in multi-loop KVL equations, KCL current division in multi-branch nodes, power balance verification ($\\sum P_{\\text{supplied}} = \\sum P_{\\text{absorbed}}$), and practical vs ideal sources.",
            "med_formula": "$$P = VI = I^2 R = \\frac{V^2}{R}, \\quad \\sum I_{\\text{in}} = \\sum I_{\\text{out}}, \\quad \\sum_{\\text{loop}} V = 0$$",
            "med_code": """# Power Balance & Passive Sign Convention Check:
# Current I = 2A enters the (+) terminal of a 12V battery and flows through 3-ohm resistor:
# Battery absorbs P_bat = +12V * 2A = +24 W (being charged!)
# Resistor absorbs P_R = I^2 * R = 4 * 3 = 12 W
# Total absorbed = 36 W -> supplied by external 18V source (18V * 2A = 36 W).""",
            "med_traps": [
                "Passive Sign Convention: If current enters the **+** terminal, power $P = +VI$ is **absorbed**; if it leaves the **+** terminal, power is **delivered**.",
                "KCL applies to BOTH single nodes AND any closed surface boundary (supernode).",
                "An ideal voltage source has $R_{\\text{int}} = 0$ (short-circuited when deactivated); an ideal current source has $R_{\\text{int}} = \\infty$ (open-circuited when deactivated)."
            ],
            "hard_focus": "Circuits with **dependent sources** (VCVS, CCVS, VCCS, CCCS), non-linear element operating points, source shifting (E-shift / I-shift), and bridge null-balance conditions.",
            "hard_formula": "$$R_{\\text{in}} = \\frac{V_{\\text{test}}}{I_{\\text{test}}} \\quad \\text{(with independent sources OFF, dependent sources KEPT ON)}$$",
            "hard_code": """# Dependent Source KVL Trap:
# Loop with 10V source, 2-ohm resistor, and VCVS = 2*Vx (where Vx = drop across 2-ohm):
# Vx = 2*I; KVL: 10 - 2*I - 2*(2*I) = 0  =>  6*I = 10  =>  I = 1.67 A""",
            "hard_traps": [
                "**NEVER** deactivate (short/open) a **dependent source** when computing equivalent resistance — keep it active and apply a `1V` or `1A` test source!",
                "If two different ideal voltage sources are connected directly in parallel with unequal voltages, the circuit violates KVL (invalid).",
                "KVL holds even for circuits containing non-linear diodes or inductors (instantaneous voltages still sum to zero)."
            ],
        },
        "kn": {
            "topic": "ಓಮ್ಸ್ & ಕಿರ್ಚಾಫ್ಸ್ ನಿಯಮಗಳು",
            "med_focus": "ಬಹು-ಲೂಪ್ KVL ಚಿಹ್ನೆ ನಿಯಮಗಳು, KCL ನೋಡ್ ಸಮೀಕರಣಗಳು, ಪವರ್ ಬ್ಯಾಲೆನ್ಸ್ ($\\sum P_{\\text{supplied}} = \\sum P_{\\text{absorbed}}$) ಮತ್ತು ಪ್ರಾಯೋಗಿಕ ಮೂಲಗಳು.",
            "med_traps": [
                "ಕರೆಂಟ್ `+` ಟರ್ಮಿನಲ್‌ಗೆ ಪ್ರವೇಶಿಸಿದರೆ ಪವರ್ ಹೀರಲ್ಪಡುತ್ತದೆ (+VI), ಹೊರಬಂದರೆ ಪೂರೈಸಲ್ಪಡುತ್ತದೆ.",
                "ಆದರ್ಶ ವೋಲ್ಟೇಜ್ ಮೂಲಕ್ಕೆ $R_{\\text{int}} = 0$ (ಶಾರ್ಟ್); ಕರೆಂಟ್ ಮೂಲಕ್ಕೆ $R_{\\text{int}} = \\infty$ (ಓಪನ್).",
                "KCL ಒಂದೇ ನೋಡ್‌ಗೆ ಮಾತ್ರವಲ್ಲದೆ ಸಂಪೂರ್ಣ ಮುಚ್ಚಿದ ಮೇಲ್ಮೈಗೂ (Supernode) ಅನ್ವಯಿಸುತ್ತದೆ."
            ],
            "hard_focus": "ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ ಸರ್ಕ್ಯೂಟ್‌ಗಳು (VCVS, CCVS, VCCS, CCCS), ಸೋರ್ಸ್ ಶಿಫ್ಟಿಂಗ್ ಮತ್ತು ಟೆಸ್ಟ್-ಸೋರ್ಸ್ ಪ್ರತಿರೋಧ ಲೆಕ್ಕಾಚಾರ.",
            "hard_traps": [
                "ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್‌ಗಳನ್ನು ಎಂದಿಗೂ ನಿಷ್ಕ್ರಿಯಗೊಳಿಸಬೇಡಿ — ಟೆಸ್ಟ್ ವೋಲ್ಟೇಜ್/ಕರೆಂಟ್ ಬಳಸಿ $R_{\\text{in}}$ ಕಂಡುಹಿಡಿಯಿರಿ.",
                "ಅಸಮಾನ ವೋಲ್ಟೇಜ್‌ನ ಎರಡು ಆದರ್ಶ ವೋಲ್ಟೇಜ್ ಮೂಲಗಳನ್ನು ಸಮಾನಾಂತರವಾಗಿ ಜೋಡಿಸಿದರೆ KVL ಉಲ್ಲಂಘನೆಯಾಗುತ್ತದೆ.",
                "KVL ರೇಖೀಯವಲ್ಲದ (non-linear) ಅಂಶಗಳಿಗೂ ಅನ್ವಯಿಸುತ್ತದೆ."
            ],
        },
        "hi": {
            "topic": "ओम और किरचॉफ के नियम",
            "med_focus": "मल्टी-लूप KVL चिह्न परिपाटी, KCL नोड समीकरण, शक्ति संतुलन ($\\sum P_{\\text{supplied}} = \\sum P_{\\text{absorbed}}$) और व्यावहारिक स्रोत।",
            "med_traps": [
                "पैसिव साइन कन्वेंशन: यदि धारा `+` टर्मिनल में प्रवेश करती है, तो शक्ति अवशोषित (+VI) होती है।",
                "आदर्श वोल्टेज स्रोत का आंतरिक प्रतिरोध $0$ (शॉर्ट) और करंट स्रोत का $\\infty$ (ओपन) होता है।",
                "KCL किसी एकल नोड के साथ-साथ किसी बंद सतह (Supernode) पर भी लागू होता है।"
            ],
            "hard_focus": "डिपेंडेंट सोर्स (VCVS, CCVS, VCCS, CCCS) सर्किट विश्लेषण, सोर्स शिफ्टिंग और टेस्ट-सोर्स द्वारा समतुल्य प्रतिरोध गणना।",
            "hard_traps": [
                "डिपेंडेंट सोर्स को कभी भी बंद (short/open) न करें — $R_{eq}$ निकालने के लिए `1V`/`1A` टेस्ट सोर्स लगाएं।",
                "असमान वोल्टेज के दो आदर्श वोल्टेज स्रोतों को समानांतर में जोड़ना KVL का उल्लंघन है।",
                "KVL नॉन-लीनियर अवयवों वाले परिपथों में भी मान्य होता है।"
            ],
        },
    },
    "Series-Parallel Circuit Analysis": {
        "subject": "Basic Circuit Analysis",
        "en": {
            "med_focus": "Voltage Divider Rule (VDR), Current Divider Rule (CDR) for 2-branch & $N$-branch circuits, Source Transformation ($V_s = I_s R_s$), and ladder network reduction.",
            "med_formula": "$$V_1 = V_{\\text{total}}\\frac{R_1}{R_1+R_2}, \\qquad I_1 = I_{\\text{total}}\\frac{R_2}{R_1+R_2}$$",
            "med_code": """# Current Divider & Source Transformation Shortcut:
# 10A source in parallel with 4-ohm & 6-ohm resistors:
# Current through 4-ohm: I_4 = 10 * [6 / (4 + 6)] = 6 A!
# Source Transform (4-ohm in parallel with 10A): V_eq = 10 * 4 = 40V in series with 4-ohm.""",
            "med_traps": [
                "In **Current Divider**, put the **OTHER** resistor in the numerator ($I_1 = I \\cdot \\frac{R_2}{R_1+R_2}$); for 3+ resistors, use conductances $I_k = I \\cdot \\frac{G_k}{\\sum G_i}$.",
                "Source transformation is valid ONLY for a resistor in **series** with a voltage source $\\leftrightarrow$ in **parallel** with a current source.",
                "A resistor in series with an ideal current source does NOT affect current into the rest of the circuit (can be ignored for external currents)."
            ],
            "hard_focus": "Delta-Star ($\\Delta \\leftrightarrow Y$) transformations for unbalanced Wheatstone bridges, symmetry/equipotential folding in resistor cubes/grids, and infinite resistor ladder networks.",
            "hard_formula": "$$R_Y = \\frac{R_a R_b}{R_a + R_b + R_c}, \\qquad R_\\Delta = \\frac{R_1 R_2 + R_2 R_3 + R_3 R_1}{R_{\\text{opp}}}$$",
            "hard_code": """# Balanced Equal-Value Delta-Star & Infinite Ladder:
# 1. Equal resistors R:  R_Y = R_Delta / 3   and   R_Delta = 3 * R_Y
# 2. Balanced Wheatstone Bridge (R1*R4 == R2*R3): Center branch carries 0A (open or short gives same Req!)""",
            "hard_traps": [
                "For identical resistors: $R_{\\Delta} = 3 R_Y$ (Delta is **3× larger** than Star).",
                "Check bridge balance ($R_1 R_4 = R_2 R_3$) FIRST before wasting time on $\\Delta \\to Y$ — if balanced, delete the middle resistor!",
                "Never transform a source if you need the voltage/current across the source resistor itself (keep the target branch untouched)."
            ],
        },
        "kn": {
            "topic": "ಸರಣಿ-ಸಮಾನಾಂತರ ಸರ್ಕ್ಯೂಟ್ ವಿಶ್ಲೇಷಣೆ",
            "med_focus": "ವೋಲ್ಟೇಜ್ ಡಿವೈಡರ್ (VDR), ಕರೆಂಟ್ ಡಿವೈಡರ್ (CDR) ಮತ್ತು ಸೋರ್ಸ್ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮೇಶನ್ ($V_s = I_s R_s$).",
            "med_traps": [
                "ಕರೆಂಟ್ ಡಿವೈಡರ್‌ನಲ್ಲಿ ಎದುರು ರೆಸಿಸ್ಟರ್ ಅನ್ನು ಅಂಶದಲ್ಲಿ (numerator) ಇರಿಸಿ ($I_1 = I \\cdot R_2/(R_1+R_2)$).",
                "ಆದರ್ಶ ಕರೆಂಟ್ ಮೂಲದೊಂದಿಗೆ ಸರಣಿಯಲ್ಲಿರುವ ರೆಸಿಸ್ಟರ್ ಹೊರಗಿನ ಕರೆಂಟ್ ಅನ್ನು ಬದಲಾಯಿಸುವುದಿಲ್ಲ.",
                "ಸರಣಿ ವೋಲ್ಟೇಜ್ ಮೂಲವನ್ನು ಸಮಾನಾಂತರ ಕರೆಂಟ್ ಮೂಲವಾಗಿ ಪರಿವರ್ತಿಸಬಹುದು."
            ],
            "hard_focus": "ಡೆಲ್ಟಾ-ಸ್ಟಾರ್ ($\\Delta \\leftrightarrow Y$) ಪರಿವರ್ತನೆ, ಅಸಮತೋಲಿತ ವೀಟ್‌ಸ್ಟೋನ್ ಬ್ರಿಡ್ಜ್ ಮತ್ತು ಸಮ್ಮಿತಿ (Symmetry) ಜಾಲಗಳು.",
            "hard_traps": [
                "ಸಮಾನ ರೆಸಿಸ್ಟರ್‌ಗಳಿಗೆ: $R_{\\Delta} = 3 R_Y$ ಮತ್ತು $R_Y = R_{\\Delta}/3$.",
                "ಡೆಲ್ಟಾ-ಸ್ಟಾರ್ ಮಾಡುವ ಮೊದಲು ಬ್ರಿಡ್ಜ್ ಸಮತೋಲನ ($R_1 R_4 = R_2 R_3$) ಪರಿಶೀಲಿಸಿ.",
                "ನೀವು ಕಂಡುಹಿಡಿಯಬೇಕಾದ ರೆಸಿಸ್ಟರ್ ಅನ್ನು ಸೋರ್ಸ್ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮೇಶನ್‌ನಲ್ಲಿ ವಿಲೀನಗೊಳಿಸಬೇಡಿ."
            ],
        },
        "hi": {
            "topic": "श्रृंखला-समानांतर सर्किट विश्लेषण",
            "med_focus": "वोल्टेज डिवाइडर (VDR), करंट डिवाइडर (CDR) नियम तथा सोर्स ट्रांसफ़ॉर्मेशन ($V_s = I_s R_s$)।",
            "med_traps": [
                "करंट डिवाइडर में अंश (numerator) में दूसरा प्रतिरोध ($R_2$) रखें।",
                "आदर्श करंट सोर्स के साथ श्रेणी में लगा प्रतिरोध बाहरी शाखाओं की धारा नहीं बदलता।",
                "श्रेणी वोल्टेज स्रोत को समानांतर करंट स्रोत में बदला जा सकता है।"
            ],
            "hard_focus": "डेल्टा-स्टार ($\\Delta \\leftrightarrow Y$) रूपांतरण, असंतुलित व्हीटस्टोन ब्रिज और सममिति (Symmetry) परिपथ।",
            "hard_traps": [
                "समान मान के प्रतिरोधों के लिए: $R_{\\Delta} = 3 R_Y$ (डेल्टा, स्टार का 3 गुना होता है)।",
                "$\\Delta \\to Y$ लगाने से पहले ब्रिज संतुलन ($R_1 R_4 = R_2 R_3$) अवश्य जांचें।",
                "जिस शाखा में धारा/वोल्टेज ज्ञात करनी हो, उसे सोर्स ट्रांसफ़ॉर्मेशन से न बदलें।"
            ],
        },
    },
    "Mesh & Nodal Analysis": {
        "subject": "Basic Circuit Analysis",
        "en": {
            "med_focus": "Inspection method for symmetric $R$ (mesh) and $G$ (nodal) matrices, handling shared resistors between two meshes, and choosing the optimal reference node (ground).",
            "med_formula": "$$[G][V] = [I], \\quad G_{ii} = \\sum G_{\\text{connected to } i}, \\quad G_{ij} = -G_{\\text{shared }(i,j)}$$",
            "med_code": """# 2-Node Nodal Inspection Setup:
# Node 1 connected to 2-ohm (to GND), 4-ohm (to Node 2), and 5A entering:
# G11 = 1/2 + 1/4 = 0.75 S;  G12 = -1/4 = -0.25 S
# Node 1 Eq: 0.75*V1 - 0.25*V2 = 5""",
            "med_traps": [
                "With **no dependent sources**, the $[R]$ (Mesh) and $[G]$ (Nodal) matrices are ALWAYS **symmetric** with positive diagonals and negative/zero off-diagonals.",
                "Pick the node with the **most branches** (or negative terminal of a grounded voltage source) as the reference ground (`0V`) to reduce unknown equations.",
                "For $B$ branches and $N$ nodes, Nodal needs $N - 1$ equations while Mesh needs $B - N + 1$ equations (planar circuits only)."
            ],
            "hard_focus": "**Supermesh** (current source shared between two meshes), **Supernode** (voltage source between two non-reference nodes), and dependent-source asymmetric $[R]/[G]$ matrices.",
            "hard_formula": "$$\\text{Supermesh: } I_2 - I_1 = I_s \\text{ (KCL)} + \\text{Outer Combined KVL Loop}$$",
            "hard_code": """# Supernode Example (10V source with + at Node 1, - at Node 2):
# Constraint Eq: V1 - V2 = 10
# Supernode KCL: Sum of currents leaving Node 1 + Sum leaving Node 2 = 0
# (Do NOT write KCL separately at Node 1 or Node 2 because current through 10V source is unknown!)""",
            "hard_traps": [
                "For a **Supernode** containing a voltage source $V_s$ between non-reference nodes, write **1 KVL constraint ($V_+ - V_- = V_s$)** and **1 combined KCL equation**.",
                "Mesh analysis ONLY applies to **planar** circuits (circuits drawable without crossing wires); Nodal works on BOTH planar and non-planar circuits.",
                "A dependent source breaks the symmetry of $[R]$ and $[G]$ matrices — always verify signs when substituting controlling variables."
            ],
        },
        "kn": {
            "topic": "ಮೆಶ್ & ನೋಡಲ್ ವಿಶ್ಲೇಷಣೆ",
            "med_focus": "ಇನ್‌ಸ್ಪೆಕ್ಷನ್ ವಿಧಾನದಿಂದ ಸಮ್ಮಿತೀಯ $[R]$ (ಮೆಶ್) ಮತ್ತು $[G]$ (ನೋಡಲ್) ಮ್ಯಾಟ್ರಿಕ್ಸ್ ರಚನೆ ಹಾಗೂ ರೆಫರೆನ್ಸ್ ನೋಡ್ ಆಯ್ಕೆ.",
            "med_traps": [
                "ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ ಇಲ್ಲದಿದ್ದರೆ $[R]$ ಮತ್ತು $[G]$ ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ಗಳು ಸಮ್ಮಿತೀಯವಾಗಿರುತ್ತವೆ (ಮುಖ್ಯ ಕರ್ಣ ಪಾಸಿಟಿವ್, ಇತರವು ನೆಗೆಟಿವ್).",
                "ಹೆಚ್ಚು ಶಾಖೆಗಳಿರುವ ನೋಡ್ ಅನ್ನು ಗ್ರೌಂಡ್ (0V) ಆಗಿ ಆರಿಸಿ.",
                "ನೋಡಲ್‌ಗೆ $N - 1$ ಸಮೀಕರಣಗಳು, ಮೆಶ್‌ಗೆ $B - N + 1$ ಸಮೀಕರಣಗಳು ಬೇಕು."
            ],
            "hard_focus": "ಸೂಪರ್‌ಮೆಶ್ (ಎರಡು ಮೆಶ್‌ಗಳ ನಡುವೆ ಕರೆಂಟ್ ಸೋರ್ಸ್), ಸೂಪರ್‌ನೋಡ್ (ಎರಡು ನೋಡ್‌ಗಳ ನಡುವೆ ವೋಲ್ಟೇಜ್ ಸೋರ್ಸ್) ಮತ್ತು ನಾನ್-ಪ್ಲಾನರ್ ಮಿತಿಗಳು.",
            "hard_traps": [
                "ಸೂಪರ್‌ನೋಡ್‌ನಲ್ಲಿ 1 ಕನ್‌ಸ್ಟ್ರೈಂಟ್ ಸಮೀಕರಣ ($V_+ - V_- = V_s$) ಮತ್ತು 1 ಸಂಯೋಜಿತ KCL ಸಮೀಕರಣ ಬರೆಯಿರಿ.",
                "ಮೆಶ್ ವಿಶ್ಲೇಷಣೆ ಕೇವಲ ಪ್ಲಾನರ್ (planar) ಸರ್ಕ್ಯೂಟ್‌ಗಳಿಗೆ ಮಾತ್ರ ಅನ್ವಯಿಸುತ್ತದೆ.",
                "ಡಿಪೆಂಡೆಂಟ್ ಸೋರ್ಸ್ ಇದ್ದಾಗ ಮ್ಯಾಟ್ರಿಕ್ಸ್ ಸಮ್ಮಿತಿ (symmetry) ಇರುವುದಿಲ್ಲ."
            ],
        },
        "hi": {
            "topic": "मेश और नोडल विश्लेषण",
            "med_focus": "इंस्पेक्शन विधि से सममित $[R]$ (मेश) व $[G]$ (नोडल) मैट्रिक्स निर्माण और रेफरेंस नोड का चयन।",
            "med_traps": [
                "बिना डिपेंडेंट सोर्स के $[R]$ और $[G]$ मैट्रिक्स हमेशा सममित होते हैं (मुख्य विकर्ण धनात्मक, अन्य ऋणात्मक)।",
                "सर्वाधिक शाखाओं वाले नोड को रेफरेंस ग्राउंड (`0V`) मानें।",
                "नोडल में $N - 1$ और मेश में $B - N + 1$ समीकरण बनते हैं।"
            ],
            "hard_focus": "सुपरमेश (साझा करंट सोर्स), सुपरनोड (दो नॉन-रेफरेंस नोड्स के बीच वोल्टेज सोर्स) तथा नॉन-प्लानर परिपथ सीमाएं।",
            "hard_traps": [
                "सुपरनोड के लिए 1 वोल्टेज संबंध ($V_+ - V_- = V_s$) और 1 संयुक्त KCL समीकरण लिखें।",
                "मेश विश्लेषण केवल प्लानर (planar) परिपथों पर लागू होता है, जबकि नोडल सभी पर।",
                "डिपेंडेंट सोर्स होने पर $[R]/[G]$ मैट्रिक्स की सममिति समाप्त हो जाती है।"
            ],
        },
    },
}


def _render_tier_content_en(topic_name: str, tier: str, spec: dict) -> dict:
    en = spec["en"]
    if tier == "medium":
        traps_md = "\n".join(f"- [x] {t}" for t in en["med_traps"])
        return {
            "title": f"Applied Problem Solving: {topic_name}",
            "desc": f"Medium-tier VTU study notes focusing on multi-step problem solving, analytical patterns, and common traps in {topic_name}.",
            "content_en": (
                f"## 1. Applied Problem Solving Focus\n"
                f"Building beyond fundamentals, this intermediate guide targets **applied engineering analysis** in **{topic_name}** ({spec['subject']}):\n\n"
                f"- **Core Focus:** {en['med_focus']}\n"
                f"- **Goal:** Transition from recalling definitions to tracing multi-step numericals, memory/circuit states, and reduction workflows accurately.\n\n"
                f"---\n\n"
                f"## 2. Key Applied Rules & Governing Equations\n\n"
                f"{en['med_formula']}\n\n"
                f"### Problem-Solving Checklist:\n"
                f"- Identify boundary conditions, constraints, and controlling variables before substituting values.\n"
                f"- Verify dimensional consistency, operator precedence, or sign conventions at each intermediate step.\n\n"
                f"---\n\n"
                f"## 3. Worked Applied Example\n\n"
                f"```c\n{en['med_code']}\n```\n\n"
                f"---\n\n"
                f"## 4. Applied Quiz & VTU Exam Quick-Check Points\n"
                f"{traps_md}\n"
            ),
        }
    else:
        traps_md = "\n".join(f"- [x] {t}" for t in en["hard_traps"])
        return {
            "title": f"Advanced & Exam Mastery: {topic_name}",
            "desc": f"Hard-tier VTU exam mastery notes covering edge cases, complex theorems, optimizations, and tricky MCQ traps in {topic_name}.",
            "content_en": (
                f"## 1. Advanced Theory & System-Level Depth\n"
                f"Designed for **high-mastery learners and VTU distinction preparation**, this advanced module explores edge cases and deep mechanics of **{topic_name}** ({spec['subject']}):\n\n"
                f"- **Advanced Scope:** {en['hard_focus']}\n"
                f"- **Objective:** Eliminate subtle conceptual traps tested in hard-tier MCQs and university derivation questions.\n\n"
                f"---\n\n"
                f"## 2. Advanced Theorems, Identities & Criteria\n\n"
                f"{en['hard_formula']}\n\n"
                f"### Mastery Analytical Strategy:\n"
                f"- Always test degenerate, boundary, and symmetry cases before executing long algebraic/code expansions.\n"
                f"- Cross-verify answers using invariants (trace/determinant, conservation of power, or time/space bounds).\n\n"
                f"---\n\n"
                f"## 3. Advanced Annotated Walkthrough\n\n"
                f"```c\n{en['hard_code']}\n```\n\n"
                f"---\n\n"
                f"## 4. Hard-Tier Exam Traps & Mastery Checkpoints\n"
                f"{traps_md}\n"
            ),
        }


def _render_tier_content_kn(topic_name: str, tier: str, spec: dict) -> dict:
    kn = spec["kn"]
    en = spec["en"]
    t_kn = kn["topic"]
    if tier == "medium":
        traps_md = "\n".join(f"- [x] {t}" for t in kn["med_traps"])
        return {
            "title_kn": f"ಅನ್ವಯಿಕ ಸಮಸ್ಯೆ ಪರಿಹಾರ (Medium): {t_kn}",
            "desc_kn": f"{t_kn} ವಿಷಯದ ಮಧ್ಯಮ ಮಟ್ಟದ VTU ಅಧ್ಯಯನ ಟಿಪ್ಪಣಿಗಳು — ಹಂತ-ಹಂತದ ಲೆಕ್ಕಾಚಾರಗಳು ಮತ್ತು ಪ್ರಮುಖ ನಿಯಮಗಳು.",
            "content_kn": (
                f"## 1. ಅನ್ವಯಿಕ ಪರಿಕಲ್ಪನೆ ವಿವರಣೆ (Medium Tier)\n"
                f"ಮೂಲಭೂತ ಅಂಶಗಳ ನಂತರ **{t_kn}** ವಿಷಯದಲ್ಲಿ ಬಹು-ಹಂತದ ಸಮಸ್ಯೆಗಳನ್ನು ಬಿಡಿಸಲು ಈ ಮಾರ್ಗದರ್ಶಿ ನೆರವಾಗುತ್ತದೆ:\n\n"
                f"- **ಮುಖ್ಯ ಗಮನ:** {kn['med_focus']}\n"
                f"- **ಉದ್ದೇಶ:** ಸೂತ್ರಗಳು ಮತ್ತು ನಿಯಮಗಳನ್ನು ನೈಜ ಪರೀಕ್ಷಾ ಸಮಸ್ಯೆಗಳಿಗೆ ನಿಖರವಾಗಿ ಅನ್ವಯಿಸುವುದು.\n\n"
                f"---\n\n"
                f"## 2. ಪ್ರಮುಖ ನಿಯಮಗಳು ಮತ್ತು ಸೂತ್ರಗಳು\n\n"
                f"{en['med_formula']}\n\n"
                f"- ಲೆಕ್ಕಾಚಾರ ಪ್ರಾರಂಭಿಸುವ ಮೊದಲು ಗಡಿ ನಿಯಮಗಳು (boundary conditions) ಮತ್ತು ಚಿಹ್ನೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.\n\n"
                f"---\n\n"
                f"## 3. ಪ್ರಾಯೋಗಿಕ ಉದಾಹರಣೆ (Worked Example)\n\n"
                f"```c\n{en['med_code']}\n```\n\n"
                f"---\n\n"
                f"## 4. ಪರೀಕ್ಷಾ ಮತ್ತು ರಸಪ್ರಶ್ನೆ ಮುಖ್ಯಾಂಶಗಳು\n"
                f"{traps_md}\n"
            ),
        }
    else:
        traps_md = "\n".join(f"- [x] {t}" for t in kn["hard_traps"])
        return {
            "title_kn": f"ಉನ್ನತ ಮಟ್ಟದ ಪರೀಕ್ಷಾ ಪಾಂಡಿತ್ಯ (Hard): {t_kn}",
            "desc_kn": f"{t_kn} ವಿಷಯದ ಕಠಿಣ ಮಟ್ಟದ VTU ಟಿಪ್ಪಣಿಗಳು — ಸಂಕೀರ್ಣ ಪ್ರಮೇಯಗಳು, ಎಡ್ಜ್ ಕೇಸ್‌ಗಳು ಮತ್ತು ಪರೀಕ್ಷಾ ಟ್ರ್ಯಾಪ್‌ಗಳು.",
            "content_kn": (
                f"## 1. ಉನ್ನತ ಮಟ್ಟದ ಸಿದ್ಧಾಂತ ಮತ್ತು ವಿಶ್ಲೇಷಣೆ (Hard Tier)\n"
                f"VTU ಪರೀಕ್ಷೆಯಲ್ಲಿ ಗರಿಷ್ಠ ಅಂಕಗಳನ್ನು ಪಡೆಯಲು **{t_kn}** ವಿಷಯದ ಆಳವಾದ ಪರಿಕಲ್ಪನೆಗಳು:\n\n"
                f"- **ಉನ್ನತ ವ್ಯಾಪ್ತಿ:** {kn['hard_focus']}\n"
                f"- **ಗುರಿ:** ಕಠಿಣ MCQ ಮತ್ತು ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಪ್ರಶ್ನೆಗಳಲ್ಲಿನ ಸೂಕ್ಷ್ಮ ದೋಷಗಳನ್ನು ತಪ್ಪಿಸುವುದು.\n\n"
                f"---\n\n"
                f"## 2. ಸುಧಾರಿತ ಪ್ರಮೇಯಗಳು ಮತ್ತು ಸಮೀಕರಣಗಳು\n\n"
                f"{en['hard_formula']}\n\n"
                f"- ಸಮ್ಮಿತಿ ಮತ್ತು ವಿಶೇಷ ಪ್ರಕರಣಗಳನ್ನು ಬಳಸಿ ವೇಗವಾಗಿ ಉತ್ತರವನ್ನು ಪರಿಶೀಲಿಸಿ.\n\n"
                f"---\n\n"
                f"## 3. ಉನ್ನತ ಮಟ್ಟದ ಉದಾಹರಣೆ (Advanced Walkthrough)\n\n"
                f"```c\n{en['hard_code']}\n```\n\n"
                f"---\n\n"
                f"## 4. ಕಠಿಣ ಪರೀಕ್ಷಾ ಎಚ್ಚರಿಕೆ ಪಾಯಿಂಟ್‌ಗಳು\n"
                f"{traps_md}\n"
            ),
        }


def _render_tier_content_hi(topic_name: str, tier: str, spec: dict) -> dict:
    hi = spec["hi"]
    en = spec["en"]
    t_hi = hi["topic"]
    if tier == "medium":
        traps_md = "\n".join(f"- [x] {t}" for t in hi["med_traps"])
        return {
            "title_hi": f"व्यावहारिक समस्या समाधान (Medium): {t_hi}",
            "desc_hi": f"{t_hi} के मध्यम स्तर के VTU अध्ययन नोट्स — चरण-दर-चरण गणना और अनुप्रयोग नियम।",
            "content_hi": (
                f"## 1. व्यावहारिक अवधारणा व्याख्या (Medium Tier)\n"
                f"मूल सिद्धांतों से आगे बढ़कर यह मध्यम-स्तरीय मार्गदर्शिका **{t_hi}** में जटिल प्रश्नों को हल करने पर केंद्रित है:\n\n"
                f"- **मुख्य बिंदु:** {hi['med_focus']}\n"
                f"- **लक्ष्य:** सिद्धांतों को बहु-चरणीय संख्यात्मक और कोडिंग प्रश्नों में सटीकता से लागू करना।\n\n"
                f"---\n\n"
                f"## 2. प्रमुख नियम और सूत्र\n\n"
                f"{en['med_formula']}\n\n"
                f"- मान रखने से पहले सीमा शर्तों, इकाइयों और चिह्न परिपाटी की जांच करें।\n\n"
                f"---\n\n"
                f"## 3. हल किया गया व्यावहारिक उदाहरण\n\n"
                f"```c\n{en['med_code']}\n```\n\n"
                f"---\n\n"
                f"## 4. परीक्षा और क्विज़ चेकपॉइंट\n"
                f"{traps_md}\n"
            ),
        }
    else:
        traps_md = "\n".join(f"- [x] {t}" for t in hi["hard_traps"])
        return {
            "title_hi": f"उच्च स्तरीय एवं परीक्षा दक्षता (Hard): {t_hi}",
            "desc_hi": f"{t_hi} के कठिन स्तर के VTU नोट्स — उन्नत प्रमेय, एज-केस और कठिन परीक्षा प्रश्न।",
            "content_hi": (
                f"## 1. उन्नत सिद्धांत एवं गहन विश्लेषण (Hard Tier)\n"
                f"उच्च दक्षता और VTU परीक्षा में शीर्ष प्रदर्शन के लिए **{t_hi}** के जटिल पहलू:\n\n"
                f"- **उन्नत क्षेत्र:** {hi['hard_focus']}\n"
                f"- **उद्देश्य:** कठिन बहुविकल्पीय प्रश्नों में आने वाले सूक्ष्म जाल (traps) और सीमा स्थितियों को समझना।\n\n"
                f"---\n\n"
                f"## 2. उन्नत प्रमेय और समीकरण\n\n"
                f"{en['hard_formula']}\n\n"
                f"- बड़े समीकरण हल करने से पहले सममिति (symmetry) और सीमा स्थितियों का परीक्षण करें।\n\n"
                f"---\n\n"
                f"## 3. उन्नत उदाहरण विश्लेषण\n\n"
                f"```c\n{en['hard_code']}\n```\n\n"
                f"---\n\n"
                f"## 4. कठिन परीक्षा चेकपॉइंट्स\n"
                f"{traps_md}\n"
            ),
        }


def build_tiered_study_notes() -> dict:
    """Returns {topic_name: {'medium': {...}, 'hard': {...}}} for all 14 topics."""
    tiered = {}
    for topic_name, spec in _TOPIC_SPECS.items():
        tiered[topic_name] = {}
        for tier in ("medium", "hard"):
            entry = {}
            entry.update(_render_tier_content_en(topic_name, tier, spec))
            entry.update(_render_tier_content_kn(topic_name, tier, spec))
            entry.update(_render_tier_content_hi(topic_name, tier, spec))
            tiered[topic_name][tier] = entry
    return tiered


TIERED_STUDY_NOTES = build_tiered_study_notes()


def generate_fallback_draft(topic_name: str, subject_name: str, difficulty: str) -> dict:
    """Builds a structured trilingual draft from TIERED_STUDY_NOTES or a topic template."""
    diff = (difficulty or "medium").strip().lower()
    if diff in ("medium", "hard") and topic_name in TIERED_STUDY_NOTES:
        data = TIERED_STUDY_NOTES[topic_name][diff]
        return {
            "title": data["title"],
            "title_kn": data["title_kn"],
            "title_hi": data["title_hi"],
            "description": data["desc"],
            "description_kn": data["desc_kn"],
            "description_hi": data["desc_hi"],
            "content": data["content_en"],
            "content_kn": data["content_kn"],
            "content_hi": data["content_hi"],
        }

    from data.complete_study_notes import COMPLETE_STUDY_NOTES
    if diff == "easy" and topic_name in COMPLETE_STUDY_NOTES:
        easy = COMPLETE_STUDY_NOTES[topic_name]
        return {
            "title": easy["title"],
            "title_kn": easy["title_kn"],
            "title_hi": easy["title_hi"],
            "description": easy["desc"],
            "description_kn": easy["desc_kn"],
            "description_hi": easy["desc_hi"],
            "content": easy["content_en"],
            "content_kn": easy["content_kn"],
            "content_hi": easy["content_hi"],
        }

    tier_label = {"easy": "Foundational Concepts", "medium": "Applied Problem Solving", "hard": "Advanced & Exam Mastery"}.get(diff, "Applied Problem Solving")
    return {
        "title": f"{tier_label}: {topic_name}",
        "title_kn": f"ಅಧ್ಯಯನ ಟಿಪ್ಪಣಿಗಳು ({diff}): {topic_name}",
        "title_hi": f"अध्ययन नोट्स ({diff}): {topic_name}",
        "description": f"{tier_label} study guide for {topic_name} ({subject_name}).",
        "description_kn": f"{topic_name} ವಿಷಯದ ಸಮಗ್ರ VTU ಮಾರ್ಗದರ್ಶಿ.",
        "description_hi": f"{topic_name} विषय के लिए VTU अध्ययन मार्गदर्शिका।",
        "content": f"## 1. Detailed Concept Explanation\nComprehensive {diff}-tier guide for **{topic_name}** ({subject_name}).\n\n## 2. Key Rules, Syntax & Formulas\n- Review governing equations and constraints.\n\n## 3. Annotated Example\nStep-by-step worked problem for {topic_name}.\n\n## 4. Quiz & VTU Exam Quick-Check Points\n- [x] Verify boundary conditions and units.",
        "content_kn": f"## 1. ವಿವರವಾದ ಪರಿಕಲ್ಪನೆ ವಿವರಣೆ\n**{topic_name}** ವಿಷಯದ {diff} ಹಂತದ ಮಾರ್ಗದರ್ಶಿ.\n\n## 2. ಪ್ರಮುಖ ನಿಯಮಗಳು ಮತ್ತು ಸೂತ್ರಗಳು\n- ಪ್ರಮುಖ ನಿಯಮಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.\n\n## 3. ಉದಾಹರಣೆ\nಹಂತ-ಹಂತದ ವಿವರಣೆ.\n\n## 4. ಪರೀಕ್ಷಾ ಮುಖ್ಯಾಂಶಗಳು\n- [x] ಮೂಲಭೂತ ಅಂಶಗಳನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
        "content_hi": f"## 1. विस्तृत अवधारणा व्याख्या\n**{topic_name}** विषय की {diff} स्तर की मार्गदर्शिका।\n\n## 2. प्रमुख नियम और सूत्र\n- मुख्य सूत्रों की समीक्षा करें।\n\n## 3. हल किया गया उदाहरण\nचरण-दर-चरण हल।\n\n## 4. परीक्षा चेकपॉइंट\n- [x] सीमा शर्तों और इकाइयों की जांच करें।",
    }
