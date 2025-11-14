const Layout = () => import("@/layout/index.vue");

export default {
  path: "/project-manage",
  name: "ProjectManage",
  component: Layout,
  redirect: "/project-manage/index",
  meta: {
    icon: "ep/collection",
    title: "项目管理",
    rank: 9
  },
  children: [
    {
      path: "/project-manage/index",
      name: "ProjectManagePage",
      component: () => import("@/views/platform/project/index.vue"),
      meta: {
        title: "项目管理"
      }
    }
  ]
} satisfies RouteConfigsTable;
