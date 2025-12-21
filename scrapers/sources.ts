export interface ScholarshipSource {
  name: string;
  url: string;
  type: "html" | "list" | "search";
}

export const SOURCES: ScholarshipSource[] = [
  {
    name: "Scholarships.com",
    url: "https://www.scholarships.com/financial-aid/college-scholarships/",
    type: "list",
  },
  {
    name: "College Board",
    url: "https://bigfuture.collegeboard.org/scholarships",
    type: "list",
  },
];

