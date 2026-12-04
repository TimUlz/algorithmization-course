fn min_max(values: &[i32; 5]) -> (i32, i32) {
    let (mut min, mut max) = (values[0], values[0]);
    for &value in &values[1..] {
        if value < min {
            min = value;
        }
        if value > max {
            max = value;
        }
    }
    (min, max)
}

fn main() {
    let temperatures: [i32; 5] = [4, -3, 0, 7, -3];
    let (min, max) = min_max(&temperatures);
    println!("Минимальная температура: {min}");
    println!("Максимальная температура: {max}");
}

#[cfg(test)]
mod tests {
    use super::min_max;

    #[test]
    fn both_arrays() {
        assert_eq!(min_max(&[4, -3, 0, 7, -3]), (-3, 7));
        assert_eq!(min_max(&[-8, -2, -7, -4, -6]), (-8, -2));
    }
}
