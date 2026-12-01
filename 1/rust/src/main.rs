use std::{collections::{BTreeMap}, fs::File, io::{BufRead, BufReader}};

const FILE_PATH: &str = "../input/input.txt";

// test: {'first part': 186276, 'second part': 193050}
// input: {'first part': 82169685, 'second part': 201179790}

fn main() {
    let file = File::open(FILE_PATH).expect("Failed to read file");

    let buffer = BufReader::new(file);

    let mut counter: BTreeMap<i32, i32> = BTreeMap::new();

    for line in buffer.lines() {
        let number: i32 = line.expect("Failed to read line").parse().expect("Failed to parse");
        *counter.entry(number).or_insert(0) += 1;
    }
    let sorted = {
        let mut to_sort: Vec<(i32, i32)>= counter.into_iter().collect();
        to_sort.sort_by(|a, b| {
            let test = a.1;
            let test2 = b.1;
            return test2.cmp(&test);
        });
        to_sort
    };
    let most_occurent = sorted.iter().take(3).fold(1, |acc, cur| acc * cur.0);
    let least_occurent = sorted.iter().rev().take(3).fold(1, |acc, cur| acc * cur.0);
    println!("{{ 'first part': {}, 'second part': {}}}", most_occurent, least_occurent);
}
