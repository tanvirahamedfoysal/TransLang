fn main() {
    let name: string = "TransLang";
    let count: int = 4;
    let unit_price: float = 1.25;
    let total: float = float(count) * unit_price;
    let truncated: int = int(-3.9);

    print(f"{name}: {count} items cost {total}; conversion result={truncated}");
    print(f"Literal braces: {{ and }}");
}
